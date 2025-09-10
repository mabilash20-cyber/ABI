from dotenv import load_dotenv
from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions
from requests import session
from prompts import AGENT_INSTRUCTION, SESSION_INSTRUCTION
from tools import get_weather, search_web, send_email, launch_app, make_call, send_whatsapp_message, get_time, get_calendar, navigate_with_maps, track_location, request_device_access, play_media, track_friend_location, alexa_assistant, access_android_settings, language_assistant, speech_to_text, text_to_speech, image_generator, video_generator, google_lens_tool, detect_objects, media_info_fetcher, music_recognition_tool
from livekit.plugins import noise_cancellation, google



load_dotenv()


class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions=AGENT_INSTRUCTION,
            llm=google.beta.realtime.RealtimeModel(
                voice="Charon"
            ),
            tools=[
                get_weather,
                search_web,
                send_email,
                launch_app,
                make_call,
                send_whatsapp_message,
                get_time,
                get_calendar,
                navigate_with_maps,
                track_location,
                request_device_access,
                play_media,
                track_friend_location,
                alexa_assistant,
                access_android_settings,
                language_assistant,
                speech_to_text,
                text_to_speech,
                image_generator,
                video_generator,
                google_lens_tool,
                detect_objects,
                media_info_fetcher,
                music_recognition_tool
            ],
        )


async def entrypoint(ctx: agents.JobContext):
    
    session = AgentSession()

    await session.start(
        room=ctx.room,
        agent=Assistant(),
        room_input_options=RoomInputOptions(
            video_enabled=True,
            noise_cancellation=noise_cancellation.BVC()
        ),
    )

    await ctx.connect()

    await session.generate_reply(
        instructions=SESSION_INSTRUCTION
    )


if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))