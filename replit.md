# TND Bot - Discord Match Management System

## Overview

TND Bot is a Discord bot designed for managing and scheduling matches for teams. The system provides automated reminder functionality, web dashboard monitoring, and comprehensive match management capabilities. The application consists of a Discord bot backend, a Flask web server for monitoring, and a JSON-based data storage system.

## User Preferences

Preferred communication style: Simple, everyday language.
Bot customizations: TND bot status message "TND is the best team in Hype"
Match creation: Simplified to auto-detect current month/year, users only specify day

## System Architecture

The application follows a modular architecture with clear separation of concerns:

- **Discord Bot Layer**: Handles Discord interactions, slash commands, and user interface
- **Match Management Layer**: Core business logic for creating, storing, and retrieving match data
- **Reminder System**: Automated notification system for upcoming matches
- **Web Dashboard**: Flask-based monitoring interface for bot status and match overview
- **Data Storage**: JSON file-based persistence for match data

## Key Components

### 1. Discord Bot (bot.py)
- **Purpose**: Main Discord integration and command handling
- **Key Features**: 
  - Slash command support for announcements
  - Event handling for bot lifecycle
  - Integration with match management and reminder systems
- **Technology**: discord.py library with async/await patterns

### 2. Match Manager (match_manager.py)
- **Purpose**: Core data management for matches
- **Key Features**:
  - CRUD operations for match data
  - JSON file-based persistence
  - Match scheduling and team assignment
- **Data Structure**: Stores match metadata including team roles, timing, descriptions, and reminder status

### 3. Reminder System (reminder_system.py)
- **Purpose**: Automated notification system for upcoming matches
- **Key Features**:
  - Time-based reminder checking (10-minute and 3-minute warnings)
  - Discord role mention integration
  - Reminder state tracking to prevent duplicates
- **Architecture**: Async task-based system integrated with Discord bot

### 4. Web Dashboard (web_server.py)
- **Purpose**: Monitoring and status interface
- **Key Features**:
  - RESTful API endpoints for status and match data
  - Real-time dashboard with Bootstrap UI
  - Bot health monitoring
- **Technology**: Flask framework with JSON API responses

### 5. Frontend Interface (templates/index.html)
- **Purpose**: Web-based dashboard for monitoring
- **Key Features**:
  - Responsive Bootstrap design
  - Real-time status indicators
  - Match statistics display
- **Technology**: HTML5, Bootstrap 5, Font Awesome icons

## Data Flow

1. **Match Creation**: Matches are created through Discord slash commands and stored in JSON format
2. **Reminder Processing**: Background tasks continuously check for upcoming matches and send notifications
3. **Web Monitoring**: Flask server provides API endpoints that serve match data to the web dashboard
4. **Data Persistence**: All match data is stored in `data/matches.json` with automatic file management

## External Dependencies

### Python Libraries
- **discord.py**: Discord API integration and bot functionality
- **Flask**: Web server framework for dashboard
- **asyncio**: Asynchronous programming support
- **threading**: Concurrent execution of web server and bot

### Frontend Dependencies
- **Bootstrap 5**: CSS framework for responsive design
- **Font Awesome**: Icon library for UI elements

### Runtime Dependencies
- **Discord Bot Token**: Required environment variable for bot authentication
- **File System Access**: For JSON data persistence in `data/` directory

## Deployment Strategy

### Environment Setup
- **Development**: Local execution with environment variables
- **Production**: Designed for container deployment with port 5000 for web interface
- **Configuration**: Environment variable-based configuration for bot tokens

### Architecture Decisions

1. **JSON File Storage**: 
   - **Problem**: Need for simple, lightweight data persistence
   - **Solution**: JSON file-based storage with automatic file management
   - **Rationale**: Simplicity over complex database setup, suitable for moderate data volumes

2. **Dual Server Architecture**:
   - **Problem**: Need for both Discord bot functionality and web monitoring
   - **Solution**: Threading approach with Flask web server and Discord bot running concurrently
   - **Rationale**: Allows independent operation of bot and monitoring without complex deployment

3. **Modular Component Design**:
   - **Problem**: Complex functionality requiring maintainable code structure
   - **Solution**: Separate classes for match management, reminders, and web serving
   - **Rationale**: Clear separation of concerns, easier testing and maintenance

4. **Async/Await Pattern**:
   - **Problem**: Discord bot requires non-blocking operations
   - **Solution**: Full async implementation with discord.py
   - **Rationale**: Prevents bot blocking and enables concurrent operations

### Deployment Considerations
- Web server runs on port 5000 by default
- Bot requires `DISCORD_BOT_TOKEN` environment variable
- Data persistence requires writable `data/` directory
- Designed for single-instance deployment (no clustering support)