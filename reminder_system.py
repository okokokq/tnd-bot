import asyncio
import discord
from datetime import datetime, timezone, timedelta
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from match_manager import MatchManager

class ReminderSystem:
    def __init__(self, bot, match_manager):
        self.bot = bot
        self.match_manager = match_manager

    async def check_reminders(self):
        """Check for matches that need reminders and send them"""
        try:
            matches = self.match_manager.get_matches_for_reminders()
            now = datetime.now(timezone.utc)

            for match in matches:
                match_time = datetime.fromisoformat(match['match_time'].replace('Z', '+00:00'))
                time_diff = match_time - now

                # Check for 10-minute reminder
                if (5 <= time_diff.total_seconds() <= 900 and
                    not match['reminders_sent']['10_minutes']):
                    await self.send_reminder(match, "10_minutes", "⏰ 10-minute reminder")
                    self.match_manager.update_reminder_status(match['id'], '10_minutes')

                # Check for 3-minute reminder
                elif (0 <= time_diff.total_seconds() <= 300 and
                      not match['reminders_sent']['3_minutes']):
                    await self.send_reminder(match, "3_minutes", "🚨 3-minute reminder")
                    self.match_manager.update_reminder_status(match['id'], '3_minutes')

        except Exception as e:
            print(f"Error in check_reminders: {e}")

    async def send_reminder(self, match, reminder_type, title):
        """Send reminder to team members"""
        try:
            # Find the guild and role
            guild = None
            role = None

            for g in self.bot.guilds:
                r = g.get_role(match['team_role_id'])
                if r:
                    guild = g
                    role = r
                    break

            if not role:
                print(f"Could not find role {match['team_role_id']} for match {match['id']}")
                return

            match_time = datetime.fromisoformat(match['match_time'].replace('Z', '+00:00'))

            # Create reminder embed
            embed = discord.Embed(
                title=f"{title} - Match Starting Soon!",
                description=f"Your match is starting soon!",
                color=discord.Color.orange(),
                timestamp=datetime.now(timezone.utc)
            )

            embed.add_field(name="Match ID", value=f"#{match['id']}", inline=True)
            embed.add_field(name="Team", value=role.mention, inline=True)
            embed.add_field(name="Match Time", value=f"<t:{int(match_time.timestamp())}:F>", inline=False)
            embed.add_field(name="Description", value=match['description'], inline=False)

            if match.get('image_url'):
                embed.set_image(url=match['image_url'])

            embed.set_footer(text="TND Bot - Don't miss your match!")

            # Send DM to each team member (exclude bots)
            members = role.members
            success_count = 0

            for member in members:
                try:
                    # Skip if member is a bot
                    if member.bot:
                        continue
                        
                    await member.send(embed=embed)
                    success_count += 1
                    await asyncio.sleep(0.5)  # Rate limiting
                except discord.Forbidden:
                    # User has DMs disabled
                    continue
                except Exception as e:
                    print(f"Error sending DM to {member}: {e}")
                    continue

            print(f"Sent {reminder_type} reminder for match {match['id']} to {success_count} members")

        except Exception as e:
            print(f"Error in send_reminder: {e}")