from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from dotenv import load_dotenv
import os

load_dotenv()

app = App(
    token=os.environ["SLACK_BOT_TOKEN"],
    signing_secret=os.environ["SLACK_SIGNING_SECRET"]
)

# TODO: track new usergroups and check for impersonation

def get_subteam_name(client, subteam_id):
    groups = client.usergroups_list()['usergroups']
    groups = {group['id']: group['name'] for group in groups}

    subteam_name = groups.get(subteam_id, subteam_id)

    return subteam_name

# Usergroup members were changed
@app.event("subteam_members_changed")
def handle_members_changed(body, client):
    event = body['event']

    subteam_id = event.get("subteam_id")
    subteam_name = get_subteam_name(client, subteam_id)

    added_users = event.get("added_users", [])
    removed_users = event.get("removed_users", [])

    # TODO: use logging for this
    print(f"""User modified for usergroup: {subteam_name}
              Users added: {added_users}
              Users removed: {removed_users}""")

if __name__ == "__main__":
    SocketModeHandler(app, os.environ["SLACK_APP_TOKEN"]).start()