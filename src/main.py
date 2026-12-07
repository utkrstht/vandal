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

# Usergroup members were changed
@app.event("subteam_members_changed")
def handle_members_changed(body):
    event = body['event']

    # TODO: use logging for this
    print(f"""User modified for subteam_id: {event.get("subteam_id")}
              Users added: {event.get("added_users", [])}
              Users removed: {event.get("removed_users", [])}""")

if __name__ == "__main__":
    SocketModeHandler(app, os.environ["SLACK_APP_TOKEN"]).start()