from hns_common.ai.groq import GroqClient

def audio_transcription(audio_file_path):
    groq_client = GroqClient()
    return groq_client.audio_transcription(audio_file_path)
    