from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from slack_sdk import WebClient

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

# Contains the last actors of usergroups edited after the bot runs
last_actor = {}

SLACK_BOT_TOKEN = os.environ['SLACK_BOT_TOKEN']
SLACK_SIGNING_SECRET = os.environ['SLACK_SIGNING_SECRET']
VANDAL_SLACK_ID = os.environ['VANDAL_SLACK_ID']

app = App(
    token=SLACK_BOT_TOKEN,
    signing_secret=SLACK_SIGNING_SECRET
)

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

def get_action_actor(subteam_id: str) -> str | None:
    # Wait for subteam_updated to update
    time.sleep(1)
    return last_actor.get(subteam_id)

def revert_unauthorized_action(subteam_id: str, added_users: list, removed_users: list, all_members: list, client: WebClient) -> None:
    # Get subteam current members
    members = set(all_members) # type: ignore

    if added_users:
        # If the bad actor added members, remove them
        members.difference_update(added_users)
    if removed_users:
        # If the bad actor removed members, readd them
        members.update(removed_users)

    client.usergroups_users_update(usergroup=subteam_id, users=list(members))

# Get actor for subteam_members_changed
@app.event("subteam_updated")
def update_last_actor(body: dict, client: WebClient) -> None:
    subteam = body['event']['subteam']
    last_actor[subteam['id']] = subteam['updated_by']
    
# Usergroup members were changed
@app.event("subteam_members_changed")
def handle_members_changed(body: dict, client: WebClient) -> None:
    event = body['event'] # if I try to type this as a dict it cries and i'm not figuring this out ok

    subteam_id: str = event.get("subteam_id")
    subteam_name: str = get_subteam_name(client, subteam_id)

    all_members: list = get_subteam_users(subteam_id, client)
    added_users: list = event.get("added_users", [])
    removed_users: list = event.get("removed_users", [])

    actor = get_action_actor(subteam_id)

    # debug: testing reversion
    if subteam_id == "S0CDTU9HV3K":
        if (actor in all_members and actor not in added_users) or actor in removed_users or actor == VANDAL_SLACK_ID:
            pass
        else:
            revert_unauthorized_action(subteam_id, added_users, removed_users, all_members, client)
            logger.info(f"Reverted unauthorized action by {actor}")

    # TODO: use logging for this
    logger.info(f"""User modified for usergroup: {subteam_name}
              Users added: {added_users}
              Users removed: {removed_users}""")

if __name__ == "__main__":
    SocketModeHandler(app, os.environ["SLACK_APP_TOKEN"]).start()