import shared_info
from shared_info import serverExports
from shared_info import serversList
import pull_info
import basics
import discord
import os
import math
async def addredirect(embed, text, message):
    ch1 = message.content.split(" ")[1].replace("#","").replace("<","").replace(">","")
    print(ch1)
    ch2 = message.content.split(" ")[2]
    
    if 'redirect' not in serversList[str(message.guild.id)]:
        serversList[str(message.guild.id)].update({'redirect':dict()})
    d = serversList[str(message.guild.id)]['redirect']
    d.update({ch1:ch2})
    serversList[str(message.guild.id)].update({'redirect':d})
    await basics.save_db(serversList)
    return(embed)
async def removeredirect(embed, text, message):
    ch1 = message.content.split(" ")[1].replace("#","").replace("<","").replace(">","")
    if 'redirect' in serversList[str(message.guild.id)]:
        if ch1 in serversList[str(message.guild.id)]['redirect']:
            del serversList[str(message.guild.id)]['redirect'][ch1]
            embed.add_field(name = 'success', value = 'yay')
            return(embed)
    embed.add_field(name = 'failed', value = 'probably no redirect found')
async def add_gm(embed, text, message):
    if len(text) != 3:
        embed.add_field(name='Invalid Format', value='Please set a new GM using this format:' + '\n' + '``-setgm [team abbreviation] [new GM, ping the user or provide their user ID number]``')
    else:
        teamToEdit = str.upper(text[1])
        gm = text[2]
        toReplace = ['<@!', '<@', '>']
        for to in toReplace:
            gm = gm.replace(to, '')
        try: gm = int(gm)
        except: embed.add_field(name='Error', value='Invalid GM. Ping the user, or provide only the numbers of their user ID.')
        teamId = None
        teams = shared_info.serverExports[str(message.guild.id)]['teams']
        for t in teams:
            if t['abbrev'] == teamToEdit:
                teamId = t['tid']
                teamName = t['region'] + ' ' + t['name']
        if teamId == None:
            embed.add_field(name='Error', value='Could not find that team. Use their abbreviation.')
        else:
            if isinstance(gm, int):
                teamList = serversList[str(message.guild.id)]['teamlist']
                teamList[str(gm)] = teamId
                await basics.save_db(serversList)
                embed.add_field(name='GM Set', value=f"Set <@!{gm}> as the {teamName} GM.")
    return(embed)

async def removegm(embed, text, message):
    teamList = serversList[str(message.guild.id)]['teamlist']
    if len(text) > 2:
 
        for word in text:
            teams = shared_info.serverExports[str(message.guild.id)]['teams']
            teamAbbrevs = []
            for t in teams:
                teamAbbrevs.append([t['abbrev'], t['tid']])
            removeUser = True

            for t in teamAbbrevs:
                if t[0] == str.upper(word):

                    usersToClear = []
                    #remove a team
                    for user, team in teamList.items():
                        if team == t[1]:
                            usersToClear.append(user)
                    removeUser = False
                    for u in usersToClear:
                        del teamList[u]
                    await basics.save_db(serversList)
                    embed.add_field(name='Team Cleared', value=f'Cleared all GMs from team {t[0]}')
        return embed
            
            
    else:
        #first check for a team
        teams = shared_info.serverExports[str(message.guild.id)]['teams']
        teamAbbrevs = []
        for t in teams:
            teamAbbrevs.append([t['abbrev'], t['tid']])
        removeUser = True
        
        for t in teamAbbrevs:
            if t[0] == str.upper(text[1]):
                usersToClear = []
                #remove a team
                for user, team in teamList.items():
                    if team == t[1]:
                        usersToClear.append(user)
                removeUser = False
                for u in usersToClear:
                    del teamList[u]
                await basics.save_db(serversList)
                embed.add_field(name='Team Cleared', value=f'Cleared all GMs from team {t[0]}')
        if removeUser:
            gm = text[1]
            toReplace = ['<@!', '<@', '>']
            for to in toReplace:
                gm = gm.replace(to, '')
            try: gm = int(gm)
            except: embed.add_field(name='Error', value='Invalid GM. Ping the user, or provide only the numbers of their user ID.')
            try:
                del teamList[str(gm)]
                embed.add_field(name='GM Removed', value=f"Removed GM <@!{gm}> from the team list.")
            except:
                embed.add_field(name='Error', value='That GM may not be on the team list.')
    return embed


async def addaward(embed, text, message):
    gid = message.guild.id
    export = shared_info.serverExports[str(gid)]
    tx = ' '.join(text[1:])
    b = tx.split(",")
    if len(b) < 2:
        embed.add_field(name = "error", value = "-addaward player, award, season (Season is optional)")
        return embed
    award = b[1].strip()
    pname = b[0].strip()
    player = basics.find_match(pname, export, False, True,settings =  shared_info.serversList[str(gid)])
    season = export['gameAttributes']['season']
    for p in export['players']:
        if p['pid'] == player:
            if len(b) == 3:
                try:
                    season = int(b[2].strip())
                except ValueError:
                    pass
            
            newaward = {'season':season,'type':award}
            for a in p['awards']:

                if a['season'] == season and a['type'].lower() == award.lower():
                    embed.add_field(name = "Award not added", value = "player already has that award for that season")
                    return embed

            p['awards'].append(newaward)
            embed.add_field(name = "Award added", value =  "Added award "+str(season)+" "+award+" from player "+p['firstName']+" "+p['lastName']+".")
    print(pname)
    print(award)
    current_dir = os.getcwd()
    path_to_file = os.path.join(current_dir, "exports", f"{str(message.guild.id)}-export.json")
    await basics.save_db(export, path_to_file)
    
    return embed

async def removeaward(embed, text, message):
    gid = message.guild.id
    export = shared_info.serverExports[str(gid)]
    tx = ' '.join(text[1:])
    b = tx.split(",")
    if len(b) < 2:
        embed.add_field(name = "error", value = "-removeaward player, award, season (Season is optional)")
        return embed
    
    award = b[1].strip()

    pname = b[0].strip()
    player = basics.find_match(pname, export, False, True,settings =  shared_info.serversList[str(gid)])
    season = export['gameAttributes']['season']
    if len(b) == 3:
        try:
            season = int(b[2].strip())
        except ValueError:
            pass
    for p in export['players']:
        if p['pid'] == player:
            index = -1
            toremove = None
            ct = 0
            for a in p['awards']:

                if a['season'] == season and a['type'].lower() == award.lower():
                    
                    index = ct
                    toremove = a
                ct += 1
            if toremove is not None:
                p['awards'].remove(toremove)

                current_dir = os.getcwd()
                path_to_file = os.path.join(current_dir, "exports", f"{str(message.guild.id)}-export.json")
                await basics.save_db(export, path_to_file)
                embed.add_field(name = "Success", value = "removed award "+str(season)+" "+award+" from player "+p['firstName']+" "+p['lastName']+".")
                return embed
            else:
                embed.add_field(name = "Failure", value = "Failed to find an award of that name for player "+p['firstName']+" "+p['lastName']+". Award names need to exactly match spelling.")

    return embed

async def autoassigngm(embed, text, message):
    print("CALLED ASSIGN GM")
    gid = message.guild.id
    ss = "Stuff done"
    teams = shared_info.serverExports[str(message.guild.id)]['teams']
    for member in message.guild.members:
        rolenames = [role.name for role in member.roles]
        for r in rolenames:

            for t in teams:


                if t['region'].strip().lower() in r.lower() or t['abbrev'] in r:

                    if t['name'].strip().lower() in r.lower():
                        toassign = t['tid']
                        teamList = serversList[str(message.guild.id)]['teamlist']
                        teamList[str(member.id)] = toassign
                        if len(ss) < 800:
                            ss = ss + "\n<@"+str(member.id)+"> got assigned to team "+t['region'].lower()+" "+t['name'].lower()
                        else:
                            if not "and more" in ss:
                                ss = ss + "and more\n"
    await basics.save_db(serversList)
    embed.add_field(name='GM Set', value=ss+"\nPLEASE DOUBLE CHECK USING TEAMLIST THAT IT IS CORRECT AND CORRECT ANY ERRORS MANUALLY USING -addgm OR -removegm. OR ELSE GOD WILL GEORGE YOU.")
    return embed
async def removetradepen(embed, text, message):
    tid = message.content.split(" ",1)[1]
    gid = message.guild.id
    try:
        tid = int(tid)
    except ValueError:
        embed.add_field(name='Provide an int', value="\nY ERRGE YOU.")
        return embed
    export = shared_info.serverExports[str(gid)]
    for e in export['events']:
        if e['eid'] == tid and e['type'] == 'trade':
            export['events'].remove(e)
            embed.add_field(name='Removed event'+"with id "+str(tid), value = "The trade is still having GONE THROUGH, the EFFECT ON TRADE PENALTY is the only thing removed. \n\nIf this is a full veto, please also manaully revert the trade in trade confirmations, and remove the trade pen associated with that trade")
            current_dir = os.getcwd()

            path_to_file = os.path.join(current_dir, "exports", f"{str(message.guild.id)}-export.json")
            await basics.save_db(export, path_to_file)
            return embed
    embed.add_field(name='cannot find event', value="with id "+str(tid))
    return embed

async def vetotrade(embed, text, message):
    """Veto a trade by ID and reverse all its effects"""
    if len(text) < 2:
        embed.add_field(name='Invalid Format', value='Please provide a trade ID: `-vetotrade [trade_id]`')
        return embed
    
    try:
        trade_id = int(text[1])
    except ValueError:
        embed.add_field(name='Invalid Trade ID', value='Trade ID must be a number.')
        return embed
    
    gid = message.guild.id
    export = shared_info.serverExports[str(gid)]
    players = export['players']
    teams = export['teams']
    events = export['events']
    picks = export['draftPicks']
    
    # Find the trade event
    trade_event = None
    for e in events:
        if e['eid'] == trade_id and e['type'] == 'trade':
            trade_event = e
            break
    
    if trade_event is None:
        embed.add_field(name='Trade Not Found', value=f'No trade found with ID {trade_id}')
        return embed
    
    try:
        # Reverse player moves
        for team_data in trade_event['teams']:
            for asset in team_data['assets']:
                if 'pid' in asset:  # It's a player
                    player_id = int(asset['pid'])
                    for p in players:
                        if p['pid'] == player_id:
                            # Find which team this player was traded FROM by looking at the trade structure
                            # The trade event stores tids as [teamTwo, teamOne] where players go from teamOne to teamTwo
                            current_tid = p['tid']
                            
                            # Find the original team by looking at the trade event structure
                            # We need to find which team this player belonged to before the trade
                            if current_tid == trade_event['tids'][0]:
                                # Player is currently on first team, so they came from second team
                                original_tid = trade_event['tids'][1]
                            else:
                                # Player is currently on second team, so they came from first team
                                original_tid = trade_event['tids'][0]
                            
                            # Move player back to original team
                            p['tid'] = original_tid
                            
                            # Remove the trade transaction from player history
                            if 'transactions' in p and p['transactions']:
                                p['transactions'] = [t for t in p['transactions'] 
                                                   if not (t.get('type') == 'trade' and 
                                                          t.get('season') == trade_event['season'] and
                                                          t.get('phase') == trade_event['phase'])]
                            
                            # Reset playing time modifier
                            p['ptModifier'] = 1
                            break
        
        # Reverse draft pick moves
        for team_data in trade_event['teams']:
            for asset in team_data['assets']:
                if 'dpid' in asset:  # It's a draft pick
                    pick_id = int(asset['dpid'])
                    for dp in picks:
                        if dp['dpid'] == pick_id:
                            # Find original owner the same way as players
                            current_tid = dp['tid']
                            
                            if current_tid == trade_event['tids'][0]:
                                original_tid = trade_event['tids'][1]
                            else:
                                original_tid = trade_event['tids'][0]
                            
                            # Move pick back to original team
                            dp['tid'] = original_tid
                            break
        
        # Reverse team trading stats (numPlayersTradedAway)
        for team_data in trade_event['teams']:
            for asset in team_data['assets']:
                if 'pid' in asset:  # Only for players
                    player_id = int(asset['pid'])
                    for p in players:
                        if p['pid'] == player_id:
                            # Find the team that originally traded this player away
                            for t in teams:
                                if t['tid'] in trade_event['tids']:
                                    if len(t['seasons']) > 0:
                                        # Calculate the same value that was added during trade
                                        value = 1 / (1 + math.exp(-(30 * ((p['valueNoPot']/100) - 0.47))))
                                        # Subtract it back
                                        t['seasons'][-1]['numPlayersTradedAway'] -= value
                                        # Ensure it doesn't go negative
                                        if t['seasons'][-1]['numPlayersTradedAway'] < 0:
                                            t['seasons'][-1]['numPlayersTradedAway'] = 0
                            break
        
        # Remove the trade event from events
        events.remove(trade_event)
        
        # Save the export
        current_dir = os.getcwd()
        path_to_file = os.path.join(current_dir, "exports", f"{str(message.guild.id)}-export.json")
        await basics.save_db(export, path_to_file)
        
        # Get team names for the response
        team_names = []
        for tid in trade_event['tids']:
            for t in teams:
                if t['tid'] == tid:
                    team_names.append(f"{t['region']} {t['name']}")
                    break
        
        embed.add_field(
            name='Trade Vetoed Successfully', 
            value=f'Trade ID {trade_id} between {" and ".join(team_names)} has been completely reversed.\n\n'
                  f'• All players moved back to original teams\n'
                  f'• All draft picks returned to original owners\n'
                  f'• Trade transactions removed from player history\n'
                  f'• Trade event deleted from records'
        )
        
    except Exception as e:
        embed.add_field(name='Error', value=f'An error occurred while vetoing the trade: {str(e)}')
        print(f"Veto trade error: {e}")
    
    return embed
async def teamlist(embed, text, message):
    gid = message.guild.id
    export = shared_info.serverExports[str(gid)]
    teams = export['teams']
    teamsList = []
    for t in teams:
        if not t['disabled']:
            teamsList.append([t['tid'], t['abbrev']])
    teamsList = sorted(teamsList, key=lambda t: t[1])
    textLines = []
    serverGmList = shared_info.serversList[str(gid)]['teamlist']
    for t in teamsList:
        gmText = ""
        for gm, team in serverGmList.items():
            if team == t[0]:
                gmText += '<@!' + gm + '>, '
        gmText = gmText[:-2]
        text = f"**{t[1]}** - {gmText}"
        textLines.append(text)
    output = []
    for i in range(0, len(textLines), 18):
        output.append(textLines[i:i+18])
    print(output)
    for o in output:
        text = ""
        for l in o:
            text += l + '\n'
            if len(text) > 900:
                embed.add_field(name='Team List', value=text)
                text = ""
        embed.add_field(name='Team List', value=text)
        
    return(embed)
