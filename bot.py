import discord
from discord.ext import commands, tasks
import asyncio
import os
from datetime import datetime, timezone, timedelta
from typing import Optional
from match_manager import MatchManager
from reminder_system import ReminderSystem

class TNDBot:
    def __init__(self):
        # Set up bot intents
        intents = discord.Intents.default()
        intents.message_content = True
        intents.guilds = True
        intents.members = True
        
        # Create bot instance
        self.bot = commands.Bot(command_prefix='!', intents=intents)
        self.match_manager = MatchManager()
        self.reminder_system = ReminderSystem(self.bot, self.match_manager)
        
        # Remove default help command to create custom one
        self.bot.remove_command('help')
        
        # Set up events and commands
        self.setup_events()
        self.setup_commands()
    
    def setup_events(self):
        @self.bot.event
        async def on_ready():
            print(f'{self.bot.user} has connected to Discord!')
            print(f'Bot is in {len(self.bot.guilds)} guilds')
            
            # Set bot status/activity
            activity = discord.Game(name="TND is the best team in Hype")
            await self.bot.change_presence(activity=activity, status=discord.Status.online)
            print('Bot status set: TND is the best team in Hype')
            
            # Start reminder system
            if not self.reminder_task.is_running():
                self.reminder_task.start()
                print('Reminder system started')
            
            # Sync slash commands
            try:
                synced = await self.bot.tree.sync()
                print(f'Synced {len(synced)} command(s)')
            except Exception as e:
                print(f'Failed to sync commands: {e}')
    
    def setup_commands(self):
        @self.bot.tree.command(name="announce", description="Make an announcement with optional image")
        async def announce(interaction: discord.Interaction, message: str, image: Optional[discord.Attachment] = None):
            """Announce command with image upload capability"""
            try:
                embed = discord.Embed(
                    title="📢 Announcement",
                    description=message,
                    color=discord.Color.blue(),
                    timestamp=datetime.now(timezone.utc)
                )
                embed.set_footer(text=f"Announced by {interaction.user.display_name}")
                
                if image:
                    # Validate image file
                    if image.content_type and image.content_type.startswith('image/'):
                        embed.set_image(url=image.url)
                    else:
                        await interaction.response.send_message("❌ Please upload a valid image file.", ephemeral=True)
                        return
                
                await interaction.response.send_message(embed=embed)
                
            except Exception as e:
                await interaction.response.send_message(f"❌ Error creating announcement: {str(e)}", ephemeral=True)
        
        @self.bot.tree.command(name="create_match", description="Create a new match")
        async def create_match(
            interaction: discord.Interaction,
            team: discord.Role,
            day: int,
            hour: int,
            minute: int,
            description: str,
            image: Optional[discord.Attachment] = None
        ):
            """Create match command"""
            try:
                # Get current month and year automatically
                now = datetime.now(timezone.utc)
                month = now.month
                year = now.year
                
                # If the day has already passed this month, move to next month
                if day < now.day:
                    if month == 12:
                        month = 1
                        year += 1
                    else:
                        month += 1
                
                # Validate input
                if day < 1 or day > 31:
                    await interaction.response.send_message("❌ Day must be between 1 and 31.", ephemeral=True)
                    return
                
                if hour < 0 or hour > 23:
                    await interaction.response.send_message("❌ Hour must be between 0 and 23.", ephemeral=True)
                    return
                
                if minute < 0 or minute > 59:
                    await interaction.response.send_message("❌ Minute must be between 0 and 59.", ephemeral=True)
                    return
                
                # Create datetime object in GMT
                try:
                    match_time = datetime(year, month, day, hour, minute, tzinfo=timezone.utc)
                except ValueError as e:
                    await interaction.response.send_message(f"❌ Invalid date: {str(e)}", ephemeral=True)
                    return
                
                # Check if match time is in the future
                if match_time <= datetime.now(timezone.utc):
                    await interaction.response.send_message("❌ Match time must be in the future.", ephemeral=True)
                    return
                
                # Handle image
                image_url = None
                if image:
                    if image.content_type and image.content_type.startswith('image/'):
                        image_url = image.url
                    else:
                        await interaction.response.send_message("❌ Please upload a valid image file.", ephemeral=True)
                        return
                
                # Create match
                match_id = self.match_manager.create_match(
                    team_role_id=team.id,
                    team_name=team.name,
                    match_time=match_time,
                    description=description,
                    image_url=image_url,
                    created_by=interaction.user.id
                )
                
                # Create embed
                embed = discord.Embed(
                    title="⚽ New Match Created",
                    description=description,
                    color=discord.Color.green(),
                    timestamp=datetime.now(timezone.utc)
                )
                
                embed.add_field(name="Match ID", value=f"#{match_id}", inline=True)
                embed.add_field(name="Team", value=team.mention, inline=True)
                embed.add_field(name="Match Time", value=f"<t:{int(match_time.timestamp())}:F>", inline=False)
                embed.add_field(name="GMT Time", value=match_time.strftime("%Y-%m-%d %H:%M GMT"), inline=False)
                
                if image_url:
                    embed.set_image(url=image_url)
                
                embed.set_footer(text=f"Created by {interaction.user.display_name}")
                
                await interaction.response.send_message(embed=embed)
                
                # Send DM to all team members
                await self.send_match_creation_dm(team, match_id, match_time, description, image_url)
                
            except Exception as e:
                await interaction.response.send_message(f"❌ Error creating match: {str(e)}", ephemeral=True)
        
        @self.bot.tree.command(name="end_match", description="End a match by ID")
        async def end_match(interaction: discord.Interaction, match_id: int):
            """End match command"""
            try:
                match = self.match_manager.get_match(match_id)
                if not match:
                    await interaction.response.send_message(f"❌ Match with ID #{match_id} not found.", ephemeral=True)
                    return
                
                self.match_manager.end_match(match_id)
                
                embed = discord.Embed(
                    title="🏁 Match Ended",
                    description=f"Match #{match_id} has been ended.",
                    color=discord.Color.red(),
                    timestamp=datetime.now(timezone.utc)
                )
                
                embed.add_field(name="Match Description", value=match['description'], inline=False)
                embed.add_field(name="Team", value=f"<@&{match['team_role_id']}>", inline=True)
                embed.set_footer(text=f"Ended by {interaction.user.display_name}")
                
                await interaction.response.send_message(embed=embed)
                
            except Exception as e:
                await interaction.response.send_message(f"❌ Error ending match: {str(e)}", ephemeral=True)
        
        @self.bot.tree.command(name="matches", description="List all active matches")
        async def list_matches(interaction: discord.Interaction):
            """List matches command"""
            try:
                matches = self.match_manager.get_active_matches()
                
                if not matches:
                    embed = discord.Embed(
                        title="📋 Active Matches",
                        description="No active matches found.",
                        color=discord.Color.orange()
                    )
                    await interaction.response.send_message(embed=embed)
                    return
                
                embed = discord.Embed(
                    title="📋 Active Matches",
                    color=discord.Color.blue(),
                    timestamp=datetime.now(timezone.utc)
                )
                
                for match in matches:
                    match_time = datetime.fromisoformat(match['match_time'].replace('Z', '+00:00'))
                    
                    field_value = f"**Team:** <@&{match['team_role_id']}>\n"
                    field_value += f"**Time:** <t:{int(match_time.timestamp())}:F>\n"
                    field_value += f"**GMT:** {match_time.strftime('%Y-%m-%d %H:%M GMT')}\n"
                    field_value += f"**Description:** {match['description']}"
                    
                    embed.add_field(
                        name=f"Match #{match['id']}",
                        value=field_value,
                        inline=False
                    )
                
                await interaction.response.send_message(embed=embed)
                
            except Exception as e:
                await interaction.response.send_message(f"❌ Error listing matches: {str(e)}", ephemeral=True)
        
        @self.bot.tree.command(name="dm_team", description="Send a private message to all members of a team role")
        async def dm_team(interaction: discord.Interaction, team: discord.Role, message: str):
            """Send DM to team members"""
            try:
                await interaction.response.defer()
                
                members = team.members
                if not members:
                    await interaction.followup.send(f"❌ No members found in {team.name} role.", ephemeral=True)
                    return
                
                success_count = 0
                failed_count = 0
                
                for member in members:
                    try:
                        # Skip if member is a bot
                        if member.bot:
                            continue
                            
                        guild_name = interaction.guild.name if interaction.guild else "Server"
                        embed = discord.Embed(
                            title=f"📨 Message from {guild_name}",
                            description=message,
                            color=discord.Color.blue(),
                            timestamp=datetime.now(timezone.utc)
                        )
                        embed.set_footer(text=f"Sent by {interaction.user.display_name}")
                        
                        await member.send(embed=embed)
                        success_count += 1
                    except discord.Forbidden:
                        failed_count += 1
                    except Exception:
                        failed_count += 1
                    
                    # Small delay to avoid rate limiting
                    await asyncio.sleep(0.5)
                
                result_embed = discord.Embed(
                    title="📬 DM Results",
                    color=discord.Color.green() if failed_count == 0 else discord.Color.orange()
                )
                
                result_embed.add_field(name="✅ Successful", value=str(success_count), inline=True)
                result_embed.add_field(name="❌ Failed", value=str(failed_count), inline=True)
                result_embed.add_field(name="👥 Total Members", value=str(len(members)), inline=True)
                
                await interaction.followup.send(embed=result_embed)
                
            except Exception as e:
                await interaction.followup.send(f"❌ Error sending DMs: {str(e)}", ephemeral=True)
        
        @self.bot.tree.command(name="help", description="Show all available commands")
        async def help_command(interaction: discord.Interaction):
            """Help command"""
            embed = discord.Embed(
                title="🤖 TND Bot Commands",
                description="Here are all available commands:",
                color=discord.Color.purple(),
                timestamp=datetime.now(timezone.utc)
            )
            
            commands_list = [
                ("📢 /announce", "Make an announcement with optional image\n`message` `[image]`"),
                ("⚽ /create_match", "Create a new match\n`team` `day` `hour` `minute` `description` `[image]`"),
                ("🏁 /end_match", "End a match by ID\n`match_id`"),
                ("📋 /matches", "List all active matches"),
                ("📨 /dm_team", "Send private message to team role members\n`team` `message`"),
                ("❓ /help", "Show this help message")
            ]
            
            for cmd_name, cmd_desc in commands_list:
                embed.add_field(name=cmd_name, value=cmd_desc, inline=False)
            
            embed.set_footer(text="TND Bot - Match Management System")
            
            await interaction.response.send_message(embed=embed)
    
    async def send_match_creation_dm(self, team: discord.Role, match_id: int, match_time: datetime, description: str, image_url: Optional[str] = None):
        """Send DM to team members when a match is created"""
        try:
            members = team.members
            if not members:
                return
            
            # Create DM embed
            embed = discord.Embed(
                title="⚽ New Match Created for Your Team",
                description=f"A new match has been scheduled for your team!",
                color=discord.Color.green(),
                timestamp=datetime.now(timezone.utc)
            )
            
            embed.add_field(name="Match ID", value=f"#{match_id}", inline=True)
            embed.add_field(name="Your Team", value="Your team has been selected", inline=True)
            embed.add_field(name="Match Time", value=f"<t:{int(match_time.timestamp())}:F>", inline=False)
            embed.add_field(name="GMT Time", value=match_time.strftime("%Y-%m-%d %H:%M GMT"), inline=False)
            embed.add_field(name="Description", value=description, inline=False)
            
            if image_url:
                embed.set_image(url=image_url)
            
            embed.set_footer(text="TND Bot - Don't miss your match!")
            
            # Send DM to each team member (exclude bots)
            for member in members:
                try:
                    # Skip if member is a bot
                    if member.bot:
                        continue
                        
                    await member.send(embed=embed)
                    await asyncio.sleep(0.5)  # Rate limiting
                except discord.Forbidden:
                    # User has DMs disabled
                    continue
                except Exception as e:
                    print(f"Error sending match creation DM to {member}: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error in send_match_creation_dm: {e}")
    
    @tasks.loop(minutes=1)
    async def reminder_task(self):
        """Check for matches that need reminders"""
        try:
            await self.reminder_system.check_reminders()
        except Exception as e:
            print(f"Error in reminder task: {e}")
    
    @reminder_task.before_loop
    async def before_reminder_task(self):
        """Wait until bot is ready before starting reminder task"""
        await self.bot.wait_until_ready()
    
    async def start_bot(self, token):
        """Start the Discord bot"""
        await self.bot.start(token)
