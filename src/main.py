from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from slack_sdk import WebClient

from dotenv import load_dotenv

from tracking import get_subteam_name, get_subteam_users, get_action_actor
from reversion import revert_unauthorized_action, warn_unauthorized_user
from database import init_db, add_usergroup, remove_usergroup

import os
import logging

logging.basicConfig(level=logging.INFO, 
                    format="[%(asctime)s] [%(name)s] %(levelname)s: %(message)s",
                    handlers=[
                        logging.StreamHandler(),
                        logging.FileHandler("logs/vandal.log")
                    ])
logger = logging.getLogger(__name__)

load_dotenv()

# Contains the last actors of usergroups edited after the bot runs
last_actor = {}

# Load protected usergroups and db connection
db_conn, protect_list = init_db()

SLACK_BOT_TOKEN = os.environ['SLACK_BOT_TOKEN']
SLACK_SIGNING_SECRET = os.environ['SLACK_SIGNING_SECRET']
VANDAL_SLACK_ID = os.environ['VANDAL_SLACK_ID']

app = App(
    token=SLACK_BOT_TOKEN,
    signing_secret=SLACK_SIGNING_SECRET
)

# TODO: track new usergroups and check for impersonation

@app.command("/protect")
def add_usergroup_to_protectlist(ack, respond, command):
    ack()

    usergroup_id = command.get('text')
    actor = command.get('user_id')
    if not usergroup_id:
        respond("Please provide a usergroup ID!")
        return

    # I'm so sorry I'm really really sorry
    usergroup_id = usergroup_id.split("|")[0].replace("<", "").replace("!", "").replace("subteam", "").replace("^", "").replace(">", "")

    resp = add_usergroup(db_conn, protect_list, usergroup_id)
    if resp:
        respond("Added usergroup ID to protect list")
        logger.info(f"{actor} added {usergroup_id} to protect list")
    else:
        respond("Failed to add usergroup ID")
        logger.error(f"{actor} tried to add {usergroup_id} to protect list but failed")

@app.command("/unprotect")
def remove_usergroup_from_protectlist(ack, respond, command, client):
    ack()

    usergroup_id = command.get('text')
    actor = command.get('user_id')

    if not usergroup_id:
        respond("Please provide a usergroup ID!")
        return

    usergroup_members = get_subteam_users(subteam_id=usergroup_id, client=client)

    if actor and actor not in usergroup_members:
        respond("You are not authorized to remove this usergroup from protect list")
        return

    # I'm so sorry I'm really really sorry
    usergroup_id = usergroup_id.split("|")[0].replace("<", "").replace("!", "").replace("subteam", "").replace("^", "").replace(">", "")

    resp = remove_usergroup(db_conn, protect_list, usergroup_id)
    if resp:
        respond("Removed usergroup ID from protect list")
        logger.info(f"{actor} removed {usergroup_id} from protect list")
    else:
        respond("Failed to remove usergroup ID")
        logger.error(f"{actor} tried to remove {usergroup_id} from protect list but failed")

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

    actor = get_action_actor(subteam_id, last_actor)

    # debug: testing reversion
    if subteam_id in protect_list:
        if (actor in all_members and actor not in added_users) or actor in removed_users or actor == VANDAL_SLACK_ID:
            pass
        else:
            revert_unauthorized_action(subteam_id, added_users, removed_users, all_members, client)
            if actor:
                warn_unauthorized_user(client, actor, subteam_id)
            logger.info(f"Reverted unauthorized action by {actor}")

    # TODO: use logging for this
    logger.info(f"""User modified for usergroup: {subteam_name}
              Users added: {added_users}
              Users removed: {removed_users}""")

if __name__ == "__main__":
    SocketModeHandler(app, os.environ["SLACK_APP_TOKEN"]).start()