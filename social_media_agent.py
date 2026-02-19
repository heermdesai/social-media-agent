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
        model="gpt-4o-mini",
        input=f"Here is a new video transcript:\n{video_transcript}\n\n"
              f"Generate a social media post on my {platform} based on that.",
        max_output_tokens=2500,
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


# Fetch transcript from a YouTube video using id
def get_transcript(video_id: str, languages: list = None) -> str:
    """..."""
    if languages is None:
        languages = ["en"]

    try:
        # Use YouTube transcript API
        ytt_api = YouTubeTranscriptApi()
        fetched_transcript = ytt_api.fetch(video_id, languages=languages)

        # Concatenate all the text from snippets in the fetched_transcript
        transcript_text = ""
        for snippet in fetched_transcript:
            transcript_text += snippet.text + " "

        return transcript_text

    except Exception as e:
        # Handle specific YouTube transcript API exceptions
        from youtube_transcript_api import (
            CouldNotRetrieveTranscript,
            VideoUnavailable,
            InvalidVideoId,
            NoTranscriptFound,
            TranscriptsDisabled
        )

        if isinstance(e, CouldNotRetrieveTranscript):
            raise CouldNotRetrieveTranscript
        elif isinstance(e, VideoUnavailable):
            raise VideoUnavailable
        elif isinstance(e, InvalidVideoId):
            raise InvalidVideoId
        elif isinstance(e, NoTranscriptFound):
            raise NoTranscriptFound
        elif isinstance(e, TranscriptsDisabled):
            raise TranscriptsDisabled
        else:
            raise e


# Run the agent
async def main():
    """
        ...
    """
    video_id = "zOFxHmjIhvY"
    transcript = get_transcript(video_id)

    msg = f"Generate a LinkedIn post based on this video transcript: {transcript}"

    # Package input for the agent
    # input_items = [{"content": msg, "role": "user"}]

    # Run content writer agent
    result = await Runner.run(content_writer_agent, msg)
    output = ItemHelpers.text_message_outputs(result.new_items)
    print("Generated Post:\n", output)

if __name__ == "__main__":
    asyncio.run(main())
