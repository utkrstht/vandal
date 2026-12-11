from slack_sdk import WebClient
from typing import Any

import time

# It makes up some bullshit error when I type client as WebClient so I give up
def get_subteam_name(client: Any, subteam_id: str) -> str:
    groups: dict = client.usergroups_list()['usergroups']
    groups = {group['id']: group['name'] for group in groups}

    subteam_name: str = groups.get(subteam_id, subteam_id)

    return subteam_name

def get_subteam_users(subteam_id: str, client: WebClient) -> list:
    members = client.usergroups_users_list(usergroup=subteam_id)['users']

    return members # type: ignore i'm too tired for this typing bullshit it works alright

def get_action_actor(subteam_id: str, last_actor) -> str | None:
    # Wait for subteam_updated to update
    time.sleep(1)
    return last_actor.get(subteam_id)