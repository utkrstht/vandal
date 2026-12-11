# vandal
Protect your Slack User Groups from vandals

Vandal tracks your usergroups for any changes, if it detects any changes from someone not already in the usergroup, vandal instantly reverts that action.

## Usage
Vandal exposes `/protect [usergroup_mention | usergroup_id]`, anyone can protect a usergroup.

If anyone not already in the usergroup attempts to modify the usergroup's members, the action will be instantly reverted, with the actor receiving a DM stating that they are not authorized to modify the usergroup (see below attached image for DM example)

![Warning DM Example](docs/images/warn_dm.png)

## Running
If you wish to host Vandal yourself, you'll first need to make a slack bot with these scopes:  
- Bot Scopes: `usergroups:read`, `usergroups:write`, `chat:write`, `commands`  

and subscribe to these events:
- `subteam_updated`, `subteam_members_changed`

and create an app-level token with the `connections:write` scope (don't forget to save it somewhere safe!).

After that, setup a Slash Command:
- name: `/protect`
- description: anything you want / `Protect your usergroup`
- usage hint: `[usergroup | usergroup_id]`

Make sure to check "Escape channels, users blah blah" in the Edit Command menu so your bot directly receives the usergroup IDs (see below image for option)

![Escape Option](docs/images/escape_option.png)

Now install the bot onto your workspace and get the Bot User OAuth Token.  

You should now have your App and Bot Tokens, Signing Secret and your bot's slack ID. 
Now fill out the `.env.example` in the repository root and rename it to `.env`.

Now run these commands:
```
# Clone the repository
git clone https://github.com/utkrstht/vandal.git

# cd into the downloaded repository
cd vandal/

# Install dependencies
pip install -r requirements.txt

# Now cd into src and create data/
cd src/ && mkdir data/

# Run.
python main.py
```

## Workings
Vandal listens for any Usergroup changes and saves the `last_updated_by` field for that Usergroup, so when a membership change happens, we can check if the Usergroup is protected and check the last actor and check if they're in the usergroup and that they weren't just added.

We were previously used Audit Logs to determine the last actor however Audit Logs contains extremely sensitive informative so that wasn't viable as a community bot.

If the actor was not authorized to modify the Usergroup, we instantly revert the action and send the user a notice/warning that they are not authorized to modify the Usergroup.

At runtime, we load the protect list from a SQLite3 database.   
When someone runs `/protect`, we save the usergroup id to the database and also add it to our local protect list because the database doesn't update the already loaded ids

## Limitations/Issues
Sometimes, a protected Usergroup may have a private channel linked to it, and sometimes that private channel has Slack Extra present inside, if anyone attempts to join such a usergroup via Slack Extra, they will get removed from the Usergroup by Vandal, but however would still be added to the linked private channel.

