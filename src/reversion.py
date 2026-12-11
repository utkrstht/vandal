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
