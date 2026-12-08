# Discord Bot

A Discord bot with music playback, a point economy and mini-game, and role management commands.

## Features

- **Music:** Streams YouTube audio in voice channels using `yt-dlp` and `FFmpeg`.
- **Economy & Mini-game:** Daily rewards (`!daily`), balance checks (`!balance`), and a shell/cup game (`!cups`).
- **Role Management:** Assign or remove roles via commands (`!addrole`, `!removerole`).
- **Help Menu:** Embed command list (`!help`).

## Commands

| Command | Description |
| :--- | :--- |
| `!help` | Show available commands. |
| `!play <url or query>` | Join a voice channel and play audio. |
| `!daily` | Claim daily points. |
| `!balance` | Check your current point balance. |
| `!cups <amount>` | Play the cups mini-game. |
| `!addrole <member> <role>` | Give a role to a member. |
| `!removerole <member> <role>` | Remove a role from a member. |

## Setup

1. Install **Python 3.10+** and **FFmpeg** (or put `ffmpeg/` in the project folder).
2. Clone the repo and install dependencies:
   ```bash
   git clone [https://github.com/your-username/your-repo.git](https://github.com/your-username/your-repo.git)
   cd your-repo
   pip install -U discord.py yt-dlp PyNaCl python-dotenv