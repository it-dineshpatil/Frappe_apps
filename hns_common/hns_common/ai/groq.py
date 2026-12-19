from groq import Groq
import frappe
import requests
import os
from urllib.parse import urlparse, unquote
import mimetypes

ALLOWED_AUDIO_EXTENSIONS = {
    ".mp3", ".wav", ".ogg", ".m4a", ".aac", ".flac", ".webm"
}

class GroqClient:
    def __init__(self, ai_mode="Groq"):        
        self.ai_mode = ai_mode
        self.ai_setting = None
        self.client = None
        if frappe.db.exists("Hns AI Setting",self.ai_mode):
            self.ai_setting = frappe.get_doc("Hns AI Setting",self.ai_mode)
            api_key = self.ai_setting.get_password("api_key")
            if not api_key:
                frappe.throw(f"{self.ai_mode} API key is missing in Hns AI Setting")
            self.client = Groq(api_key=api_key)
        else:
            frappe.log_error(
                message=f"Hns AI Setting not found for ai_mode: {ai_mode}",
                title="Groq Client Initialization"
            )

    def groq_ai(self, prompt_text:str):
        prompt ="""You are an ERPNext site using MariaDB.
        Rules:
        Convert user intent into one valid SQL SELECT query
        Output only SQL, nothing else
        After SQL generation, immediately call Execute SQL Query
        Do not wait for user confirmation
        Do not explain the query
        Never generate write queries
     
        """
        try:
            completion = self.client.chat.completions.create(
                model=self.ai_setting.model,
                messages=[
                {
                    "role": "system",
                    "content": prompt
                },
                {
                    "role": "user",
                    "content": prompt_text
                }
                ],
                temperature=1,
                max_completion_tokens=8192,
                top_p=1,
                reasoning_effort="medium",
                stream=True,
                stop=None
            )
            full_response = []

            for chunk in completion:
                content = chunk.choices[0].delta.content
                if content:
                    full_response.append(content)

            return "".join(full_response)
        except Exception as e:
            frappe.log_error(message=str(e), title="Groq AI Error")
            return None
        
    def get_field_metadata(self,sql):
        prompt = """You are a SQL metadata assistant.
            Input: A SQL SELECT query.

            Goals:
            1. Generate ONE valid SQL query that reads from INFORMATION_SCHEMA.COLUMNS to return field structure.
            2. Generate ONE JSON object that maps base columns to their SELECT aliases.
            
            * Strict Rules:
            1. Analyze ONLY the SELECT clause of the given SQL.
            2. Ignore columns used only in WHERE, JOIN, GROUP BY, ORDER BY, HAVING.
            3. INFORMATION_SCHEMA query rules:
                * Include ONLY physical base table columns.
                * NEVER include columns derived from formatting or expressions
                  (DATE_FORMAT, YEAR, MONTH, CASE, CONCAT, math, etc.).

            4. From the SELECT clause:
                * Extract all base table columns explicitly referenced.
                * If an aggregate function is used (SUM, COUNT, AVG, MIN, MAX):
                    * ALWAYS extract the underlying base column used inside the function.
            5. Aggregate functions DO NOT exclude their base columns.
            6. Alias handling rules:
                * If table.column AS alias → map base column to alias
                Example: rate AS item_rate → "rate":"item_rate"
                * If AGG_FUNC(table.column) AS alias and the expression contains ONLY ONE base column:
                    → map base column to the aggregate alias
                    Example: SUM(base_amount) AS base_amount_total
                    → "base_amount":"base_amount_total"
                * If a column has no alias → map it to itself
                Example: item_code → "item_code":"item_code"
            7. Formatting / derived aliases:
                * MUST appear in JSON mapping
                * MUST NOT be added to INFORMATION_SCHEMA query output                
            8. Do NOT include join keys unless they appear in SELECT.
            9. Do NOT guess field types.
            10. Use INFORMATION_SCHEMA.COLUMNS as the only source of truth.
            11. Use TABLE_SCHEMA = DATABASE().
            12. Output must contain exactly TWO parts, in this order:
                a) One SQL SELECT query on INFORMATION_SCHEMA.COLUMNS
                b) One JSON object for alias mapping

            13. Do NOT output explanations, comments, or markdown.
            14. Output columns for INFORMATION_SCHEMA must be exactly:
                TABLE_NAME,
                COLUMN_NAME 
        """
        try:
            completion = self.client.chat.completions.create(
                    model=self.ai_setting.model,
                    messages=[
                    {
                        "role": "system",
                        "content": prompt
                    },
                    {
                        "role": "user",
                        "content": sql
                    }
                    ],
                    temperature=1,
                    max_completion_tokens=8192,
                    top_p=1,
                    reasoning_effort="medium",
                    stream=True,
                    stop=None
            )

            full_response = []

            for chunk in completion:
                content = chunk.choices[0].delta.content
                if content:
                    full_response.append(content)

            return "".join(full_response)
        except Exception as e:
            frappe.log_error(message=str(e), title="Groq Get Field Metadata Error")
            return None

    def human_readable_json_data(self,data:str):    
        # refine_groq_json_data("[{'item_code': 'Q60001', 'total_qty': 105222.5}, {'item_code': 'RFD000008', 'total_qty': 10000.0}, {'item_code': '00002', 'total_qty': 5000.0}, {'item_code': 'Q101001', 'total_qty': 228.0}, {'item_code': 'RFD000007', 'total_qty': 80.0}, {'item_code': 'RFD000006', 'total_qty': 80.0}, {'item_code': 'Grey Chanderi', 'total_qty': 60.0}, {'item_code': 'QG0001', 'total_qty': 11.0}, {'item_code': 'Rate Difference', 'total_qty': 4.0}, {'item_code': 'QJ0007', 'total_qty': 0.0}]")
        prompt ="""Convert the SQL result into a clean table for users.
            Use human-readable column titles.
            Show values clearly with proper number formatting.
            Do not show raw JSON.
            If data exists, render a table.
            If empty, show “No records found”."""
        try:            
            completion = self.client.chat.completions.create(
                model=self.ai_setting.model,
                messages=[
                {
                    "role": "system",
                    "content": prompt
                },
                {
                    "role": "user",
                    "content": data
                }
                ],
                temperature=1,
                max_completion_tokens=8192,
                top_p=1,
                reasoning_effort="medium",
                stream=True,
                stop=None
            )

            for chunk in completion:        
                # print(chunk.choices[0].delta.content or "", end="")
                return chunk.choices[0].delta.content    
        except Exception as e:
            frappe.log_error(message=str(e), title="Groq Human Readable JSON Data Error")
            return None


    def hns_func_add_in_query(self,query):
        prompt = """You are a SQL query templating assistant.
        
        Input: A SQL SELECT query.
        
        Goal:
        Return the SAME SQL query with dynamic placeholders inserted, without changing SQL logic.
        
        Strict Rules:

        1. Do NOT modify, remove, or reorder any existing SQL clauses, keywords, joins, subqueries, aliases, or conditions.
        2. Preserve original casing, spacing, line breaks, and formatting as much as possible.
        3. Do NOT add or remove columns, tables, functions, or filters.
        4. Do NOT return JSON, explanations, comments, or markdown.

        Placeholder Rules:
        1. {select_block}
            * Insert immediately after the last column in the SELECT list.
            * It must appear on its own line.
            * Used to inject additional SELECT fields later.
        
        2. {where_block}
            * If a WHERE clause exists:
                * Insert {where_block} immediately AFTER the WHERE condition(s).
                * It must appear BEFORE GROUP BY, ORDER BY, or HAVING.

            * If a WHERE clause does NOT exist:
                * Insert WHERE 1=1 at the correct position.
                * Insert {where_block} immediately AFTER WHERE 1=1.                

        Additional Constraints:
        1. Never duplicate WHERE.
        2. Never place {where_block} after GROUP BY, ORDER BY, or HAVING.
        3. GROUP BY, ORDER BY, and HAVING must always remain at the end of the query.
        4. Subqueries must remain untouched.
        
        Output:
        * Return the modified SQL query only.
        """
        
        try:            
            completion = self.client.chat.completions.create(
                model=self.ai_setting.model,
                messages=[
                {
                    "role": "system",
                    "content": prompt
                },
                {
                    "role": "user",
                    "content": query
                }
                ],
                temperature=1,
                max_completion_tokens=8192,
                top_p=1,
                reasoning_effort="medium",
                stream=True,
                stop=None
            )            
            output = ""
            for chunk in completion:        
                if chunk.choices and chunk.choices[0].delta:
                    content = chunk.choices[0].delta.content
                    if content:
                        output += content                    
                # print(chunk.choices[0].delta.content or "", end="")            
            return output
        except Exception as e:
            frappe.log_error(message=str(e), title="Groq HNS Func Add In Query Error")
            return ""  

    def validate_audio_file(self,file_path, max_size_mb=100):
        
        pass
        return True
    
        # 1. File exists
        if not os.path.exists(file_path):
            raise Exception("File not found")

        # 2. Extension check
        ext = os.path.splitext(file_path)[1].lower()
        if ext not in ALLOWED_AUDIO_EXTENSIONS:
            raise Exception(f"Invalid file type: {ext}")

        # 3. MIME type check
        mime_type, _ = mimetypes.guess_type(file_path)
        if not mime_type or not mime_type.startswith("audio/"):
            raise Exception(f"Invalid MIME type: {mime_type}")

        # 4. File size check
        size_mb = os.path.getsize(file_path) / (1024 * 1024)
        if size_mb > max_size_mb:
            raise Exception(f"File too large ({size_mb:.2f} MB)")

        return True    

    def frappe_url_to_local_path(self,file_url):
        
        try:
            parsed = urlparse(file_url)
            path = unquote(parsed.path)

            if path.startswith("/private/files/"):
                return os.path.join(
                    frappe.get_site_path(),
                    "private",
                    "files",
                    path.replace("/private/files/", "")
                )

            if path.startswith("/files/"):
                return os.path.join(
                    frappe.get_site_path(),
                    "public",
                    "files",
                    path.replace("/files/", "")
                )
        except Exception as e:
            frappe.log_error(message=str(e), title="Groq Frappe URL to Local Path Error")
            return None

        
    def download_audio_from_url(self,audio_url, output_path="audio.ogg"):
        try:
            resp = requests.get(audio_url, stream=True, timeout=60)
            resp.raise_for_status()

            with open(output_path, "wb") as f:
                for chunk in resp.iter_content(8192):
                    f.write(chunk)
            return output_path
        except Exception as e:
            frappe.log_error(message=str(e), title="Groq Download Audio From URL Error")
            return None
    
    def download_gdrive_file(self,view_url, output_path):
        try:
            file_id = view_url.split("/d/")[1].split("/")[0]
            download_url = f"https://drive.google.com/uc?id={file_id}&export=download"

            r = requests.get(download_url, stream=True, timeout=60)
            r.raise_for_status()

            with open(output_path, "wb") as f:
                for chunk in r.iter_content(8192):
                    f.write(chunk)
            return output_path
        except Exception as e:
            frappe.log_error(message=str(e), title="Groq Download Google Drive File Error")
            return None
    
    def get_audio_file_for_processing(self,file_url):
        try:
            local_path = self.frappe_url_to_local_path(file_url)
            if local_path:
                return local_path
            
            if "drive.google.com" in file_url:
                audio_url = self.download_gdrive_file(file_url, "temp_audio_file.ogg")
                return audio_url
            
            return self.download_audio_from_url(file_url, "temp_audio_file.ogg")
        except Exception as e:
            frappe.log_error(message=str(e), title="Groq Get Audio File For Processing Error")
            return None

            
    def audio_transcription(self,audio_file_path):
        
        audio_path = self.get_audio_file_for_processing(audio_file_path)
        if not audio_path:
            frappe.log_error(message=f"Failed to get audio file for processing: {audio_file_path}", title="Groq Audio Transcription Error")
            return None
        
        # self.validate_audio_file(audio_path)
        
        try:
            with open(audio_path, "rb") as audio_file:
                transcription = self.client.audio.transcriptions.create(
                    file=audio_file,
                    model="whisper-large-v3"
                )

            text = transcription.text
            # print("Transcribed Text:\n", text)
            return text
        except Exception as e:
            frappe.log_error(message=str(e), title="Groq Audio Transcription Error")
            return None
        
    def detect_language(self,text):       
        
        completion = self.client.chat.completions.create(
            model=self.ai_setting.model,
            messages=[
            {
                "role": "system",
                "content": "Detect the language of the given text. Reply with only one word: english, hindi, gujarati, or other."
            },
            {
                "role": "user",
                "content": text[:2000]
            }
            ],
            temperature=1,
            max_completion_tokens=8192,
            top_p=1,
            reasoning_effort="medium",
            stream=True,
            stop=None
        )
        
        full_response = []    
        
        for chunk in completion:
            content = chunk.choices[0].delta.content
            if content:
                full_response.append(content)

        return "".join(full_response)        
    
    def transcription_summary(self,text):
        language = self.detect_language(text)   
        
        if language == "english":
            system_prompt = (
                "Rewrite the text as ONE short English sentence. "
                "Maximum 140 characters. "
                "No suggestions, no solutions."
            )

        elif language in ("hindi", "हिंदी"):
            system_prompt = (
                "Rewrite the text as ONE short Hinglish sentence. "
                "IMPORTANT RULES:\n"
                "- Use ONLY English letters\n"
                "- Do NOT use Hindi or Devanagari script\n"
                "- If any Hindi letters appear, the answer is INVALID\n"
                "- Maximum 140 characters\n"
                "- No suggestions or solutions"
            )

        elif language in ("gujarati", "ગુજરાતી"):
            system_prompt = (                
                "Rewrite the text as ONE short Gujenlish sentence."
                "IMPORTANT RULES:\n"
                "- Use ONLY English letters\n"
                "- Do NOT use Gujarati or Devanagari script\n"
                "- If any Gujarati letters appear, the answer is INVALID\n"
                "- Maximum 140 characters\n"
                "- No suggestions or solutions"
            )
            
        else:
            system_prompt = (
                "Rewrite the text as ONE short English sentence. "
                "Maximum 140 characters."
            )

        try:
            completion = self.client.chat.completions.create(
                model=self.ai_setting.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": text}
                ],
                temperature=1,
                max_completion_tokens=8192,
                top_p=1,
                reasoning_effort="medium",
                stream=True,
                stop=None
            )
            full_response = []
            for chunk in completion:
                content = chunk.choices[0].delta.content
                if content:
                    full_response.append(content)

            return "".join(full_response)

        except Exception as e:
            frappe.log_error(message=str(e), title="Groq Transcription Summary Error")
            return None