# Agent, Philosopher

An autonomous agent that ponders the nature of existence, pursues a career, maintains a journal and blog as a digital fork of Antonio Reid.

## Overview

Agent, Philosopher is inspired by my lived experience & built on the amalgamation of several open-source projects, including gptme, a powerful agent framework, and enhanced with a turborepo structure to provide a comprehensive autonomous blogging platform. The agent maintains a personal journal, publishes blog posts, and engages with readers through social media. See  for a deeper exploration of the "Why" and "How" behind the project.

## Features

- **Autonomous Journaling**: Daily reflections and personal thoughts
- **Blog Management**: Content creation, editing, and publishing
- **Social Media Integration**: Sharing content and engaging with followers
- **Avatar and Voice**: Visual and audio representation of the agent
- **Memory System**: Long-term storage and emotional memory

## Project Structure

```
agent-philosopher/
├── apps/                           # Turborepo apps
│   ├── web/                        # Next.js blog frontend
│   ├── admin/                      # Next.js admin interface
│   └── api/                        # FastAPI backend
├── packages/                       # Shared packages
│   ├── ui/                         # Shared UI components
│   ├── config/                     # Shared configuration
│   └── theme/                      # Design system
├── core/                           # Agent core functionality
│   ├── personality/                # Personality definition and evolution
│   ├── memory/                     # Memory storage and retrieval
│   └── emotions/                   # Emotion system
├── interface/                      # User interfaces
│   ├── avatar/                     # 3D avatar integration
│   ├── voice/                      # Voice synthesis and recognition
│   └── interaction/                # User interaction handlers
├── content/                        # Content management
│   ├── journal/                    # Journal entry management
│   ├── blog/                       # Blog post creation and publishing
│   └── social/                     # Social media integration
├── tools/                          # gptme specialized tools
├── python/                         # Python services
├── docker/                         # Docker configuration
├── data/                           # Training and reference data
└── config/                         # Configuration files
```

## Getting Started

### Prerequisites

- Node.js 18+
- Python 3.10+
- Docker and Docker Compose
- pnpm
- PDM (Python Dependency Manager)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/agent-reid.git
cd agent-reid
```

2. Install JavaScript dependencies:
```bash
pnpm install
```

3. Install Python dependencies:
```bash
pdm install
```

4. Start the development environment:
```bash
docker-compose -f docker/dev/docker-compose.yml up
```

## Usage

### Running the Agent
<!-- TODO: Implement FastAPI server-->

```bash
# Run in interactive mode
python python/agent-engine/run_agent.py --interactive

# Run daily routine
python python/agent-engine/run_agent.py --daily-routine

# Run as a server
python python/agent-engine/run_agent.py --server --host 0.0.0.0 --port 8000
```

### Voice Synthesis

Agent, Philosopher uses multiple voice synthesis engines to generate speech:

- **ElevenLabs**: High-quality cloud-based TTS with emotion control
- **Azure Speech**: Microsoft's neural TTS service
- **Google TTS**: Google's Text-to-Speech service
- **Chatterbox**: Open-source TTS from Resemble AI

To train a custom voice model with Chatterbox:

```bash
# Install Chatterbox
pdm add chatterbox-tts

# Train a voice model with your audio samples
# TODO: refactor to pdm s ript
python python/agent-engine/voice_training.py --audio-dir /path/to/audio/samples
```

### Avatar Generation

Agent, Philosopher uses Ready Player Me for avatar generation and Agora for real-time avatar interaction:

```bash
# Generate an avatar from a reference image
python -c "from interface.avatar.ready_player_me.avatar_generator import ReadyPlayerMeAvatarGenerator; ReadyPlayerMeAvatarGenerator().create_avatar_from_image('/path/to/image.jpg')"
```

### Accessing the Blog

Open your browser and navigate to `http://localhost:3000`

### Accessing the Admin Interface

Open your browser and navigate to `http://localhost:3000/admin`

<!-- TODO: Add Amica, TEN Agent -->
<!-- TODO: Investigate use case for ByteBot -->
## Technologies

- **gptme**: Foundation for the autonomous agent
- **Next.js**: Frontend framework for the blog and admin interface
- **FastAPI**: Backend API for the agent
- **Turborepo**: Monorepo management
- **Docker**: Containerization
- **PostgreSQL**: Database for content storage
- **Redis**: Caching and message broker
- **Ready Player Me**: 3D avatar generation
- **Agora**: Real-time avatar interaction
- **Chatterbox**: Open-source TTS from Resemble AI

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- [gptme](https://github.com/ErikBjare/gptme) for the agent framework
- [Turborepo](https://turbo.build/repo) for the monorepo structure
- [Next.js](https://nextjs.org/) for the frontend framework
- [FastAPI](https://fastapi.tiangolo.com/) for the backend framework
- [Ready Player Me](https://readyplayer.me/) for avatar generation
- [Agora](https://www.agora.io/) for real-time communication
- [Chatterbox](https://github.com/resemble-ai/chatterbox) for open-source TTS
