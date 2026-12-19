# Copyright (c) 2026, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from hns_common.ai.groq import GroqClient
AI_GROQ = "Groq"
AI_GEMINI = "Gemini"
AI_OPENAI = "ChatGPT"

class _Document(Document):
    
	def ai_client(self):

		if self.name == AI_GROQ:
			return GroqClient(ai_mode=self.name)

		# elif setting.name == AI_GEMINI:
		#     return GeminiClient(ai_mode=setting.name)

		# elif setting.name == AI_OPENAI:
		#     return OpenAIClient(ai_mode=setting.name)

		else:
			return None

class HnsAISetting(_Document):    
	pass
	