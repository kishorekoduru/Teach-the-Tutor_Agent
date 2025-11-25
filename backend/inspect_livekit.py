import livekit.agents
try:
    import livekit.agents.llm
    print("livekit.agents.llm attributes:", dir(livekit.agents.llm))
except ImportError:
    print("livekit.agents.llm not found")

print("livekit.agents attributes:", dir(livekit.agents))
