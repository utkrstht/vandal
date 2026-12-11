from slack_sdk import WebClient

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

def warn_unauthorized_user(client: WebClient, user_id: str, subteam_id: str) -> None:
    blocks = [
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": (
                    "Hiya!\n\n"
                    f"You are not authorized to modify this Usergroup: <!subteam^{subteam_id}>\n\n"
                    "Please do not attempt to modify this Usergroup anymore. Thanks!"
                ),
            },
        },
        {
            "type": "context",
            "elements": [
                {
                    "type": "mrkdwn",
                    "text": "If this is a mistake, please DM <@U092KBRD5SB>",
                }
            ],
        },
    ]

    client.chat_postMessage(
        channel=user_id,
        blocks=blocks,
        text=f"Hiya!\n\nYou are not authorized to modify this usergroup: <!subteam^{subteam_id}>\n\nPlease do not attempt to modify the usergroup anymore. Thanks!\n\n(If this is a mistake, please DM <@U092KBRD5SB>)"
    )