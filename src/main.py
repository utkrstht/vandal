from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from slack_sdk import WebClient
from slack_sdk.audit_logs import AuditLogsClient

from dotenv import load_dotenv
from typing import Any

import os
import time
import logging

logging.basicConfig(level=logging.INFO, 
                    format="[%(asctime)s] [%(name)s] %(levelname)s: %(message)s",
                    handlers=[
                        logging.StreamHandler()
                    ])
logger = logging.getLogger(__name__)

load_dotenv()

app = App(
    token=os.environ["SLACK_BOT_TOKEN"],
    signing_secret=os.environ["SLACK_SIGNING_SECRET"]
)

audit_client = AuditLogsClient(token=os.environ["SLACK_USER_TOKEN"])

# TODO: track new usergroups and check for impersonation

# It makes up some bullshit error when I type client as WebClient so I give up
def get_subteam_name(client: Any, subteam_id: str) -> str:
    groups: dict = client.usergroups_list()['usergroups']
    groups = {group['id']: group['name'] for group in groups}

    subteam_name: str = groups.get(subteam_id, subteam_id)

    return subteam_name

def get_subteam_users(subteam_id: str, client: WebClient) -> list:
    members = client.usergroups_users_list(usergroup=subteam_id)['users']

    return members # type: ignore i'm too tired for this typing bullshit it works alright

def get_action_actor(subteam_id: str, timestamp: int, changed_users: list) -> str | None:
    # Let audit index the event
    time.sleep(2)

    audit_resp = audit_client.logs(oldest=timestamp - 10, latest=timestamp + 12, action='usergroup_updated', limit=20)
    audit_logs = audit_resp.body.get('entries', []) # type: ignore i wish i hadn't enabled type cheking

    actor = None
    
    for log in audit_logs:
        entity = str(log.get('entity', ""))
        details = str(log.get('details', ""))

        # If the event is for our usergroup
        if subteam_id in entity:
            # If any changed users show up in event details
            if any(user in details for user in changed_users):
                actor = log.get('actor')

    return actor

def revert_unauthorized_action(subteam_id: str, added_users: list, removed_users: list, all_members: list, client: WebClient) -> None:
    # Get subteam current members
    members = set(all_members) # type: ignore

    if added_users:
        # If the bad actor added members, remove them
        members.difference_update(added_users)
    if removed_users:
        # If the bad actor removed members, readd them
        members.update(added_users)

    client.usergroups_users_update(usergroup=subteam_id, users=list(members))

# Usergroup members were changed
@app.event("subteam_members_changed")
def handle_members_changed(body: dict, client: WebClient) -> None:
    event = body['event'] # if I try to type this as a dict it cries and i'm not figuring this out ok
    event_timestamp: int = event.get("date_update")

    subteam_id: str = event.get("subteam_id")
    subteam_name: str = get_subteam_name(client, subteam_id)

    all_members: list = get_subteam_users(subteam_id, client)
    added_users: list = event.get("added_users", [])
    removed_users: list = event.get("removed_users", [])

    actor = get_action_actor(subteam_id, event_timestamp, added_users+removed_users)

    # debug: testing reversion
    if subteam_id == "S0CDTU9HV3K":
        if actor in all_members and actor not in added_users:
            pass
        revert_unauthorized_action(subteam_id, added_users, removed_users, all_members, client)
        logger.info(f"Reverted unauthorized action by {actor}")
        
    # TODO: use logging for this
    logger.info(f"""User modified for usergroup: {subteam_name}
              Users added: {added_users}
              Users removed: {removed_users}""")

if __name__ == "__main__":
    SocketModeHandler(app, os.environ["SLACK_APP_TOKEN"]).start()