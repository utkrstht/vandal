from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from slack_sdk import WebClient

from dotenv import load_dotenv
from typing import Any

import os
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

# TODO: track new usergroups and check for impersonation

# It makes up some bullshit error when I type client as WebClient so I give up
def get_subteam_name(client: Any, subteam_id: str) -> str:
    groups: dict = client.usergroups_list()['usergroups']
    groups = {group['id']: group['name'] for group in groups}

    subteam_name: str = groups.get(subteam_id, subteam_id)

    return subteam_name

def revert_unauthorized_action(subteam_id: str, added_users: list, removed_users: list, client: WebClient) -> None:
    # Get subteam current members
    members = client.usergroups_users_list(usergroup=subteam_id)['users']
    members = set(members) # type: ignore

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
    event = body['event']

    subteam_id: str = event.get("subteam_id")
    subteam_name: str = get_subteam_name(client, subteam_id)

    added_users: list = event.get("added_users", [])
    removed_users: list = event.get("removed_users", [])

    # debug: testing reversion
    if subteam_id == "S0CDTU9HV3K":
        revert_unauthorized_action(subteam_id, added_users, removed_users, client)

    # TODO: use logging for this
    logger.info(f"""User modified for usergroup: {subteam_name}
              Users added: {added_users}
              Users removed: {removed_users}""")

if __name__ == "__main__":
    SocketModeHandler(app, os.environ["SLACK_APP_TOKEN"]).start()