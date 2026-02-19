"""making social media agent that takes content based on YouTube transcript
    and generates content for other platforms"""

# Importing packages and modules
import asyncio
import os

import openai
from youtube_transcript_api import YouTubeTranscriptApi
from agents import Agent, Runner, WebSearchTool, function_tool, ItemHelpers
from openai import OpenAI
from dotenv import load_dotenv
from dataclasses import dataclass
from typing import List

# Get OpenAI API Key
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Define tools for agent

# Tool: Generate social media content from trnascript
@function_tool
def generate_content(video_transcript: str, platform: str):
    print(f"Generating content for {platform}...")

    # Initialize OpenAI client
    client = OpenAI(api_key=OPENAI_API_KEY)

    # Generate content
    response = client.responses.create(
        model='gpt-4o',
        input=[
            {"role": "user", "content": f"Here is a new video transcript:\n{video_transcript}\n\n"
                                        f"Generate a social media post on my {platform} based on that."}
        ],
        max_output_tokens=2500
    )

    return response.output_text


# Define agent (content writer agent)

@dataclass
class Post:
    platform: str
    content: str


content_writer_agent = Agent(
    name="Assistant",
    instructions="You are a content writer for a social media platoform."
                 "You will be given a video transcript and a social media platform. "
                 "You will generate a social media post based on the video transcript "
                 "and the social media platforms."
                 "You may search the web for up-to-date information on the topic "
                 "and fill in some useful details if needed.",
    model="gpt-4o-mini",
    tools=[generate_content, WebSearchTool()],
    output_type=List[Post]
)


# Fetch transcript from a youtube video using id
def get_transcript(video_id: str) -> str:
    """..."""
    ytt_api = YouTubeTranscriptApi()
    fetched_transcript = ytt_api.fetch(video_id)

    return fetched_transcript
