from hns_common.hns_ai_provider.doctype.hns_ai_provider.hns_ai_provider import (
    build_ai_response,
    send_ai_post_request,
)


def _normalize_gemini_model(model):
    if model.startswith("models/"):
        return model[7:]
    return model


def _build_gemini_payload(prompt, base64_data=None, mime_type=None, response_mime_type=None, temperature=None):
    parts = [{"text": prompt}]
    if base64_data:
        parts.append({"inlineData": {"mimeType": mime_type or "image/png", "data": base64_data}})

    generation_config = {}
    if response_mime_type:
        generation_config["response_mime_type"] = response_mime_type
    if temperature is not None:
        generation_config["temperature"] = temperature

    payload = {"contents": [{"parts": parts}]}
    if generation_config:
        payload["generationConfig"] = generation_config
    return payload


def _extract_gemini_response(raw_response):
    if raw_response and raw_response.get("candidates"):
        text = raw_response["candidates"][0]["content"]["parts"][0]["text"].strip()
        return text, raw_response.get("usageMetadata") or {}
    return None


def call_gemini_api(
    provider_config,
    prompt,
    base64_data=None,
    mime_type=None,
    response_mime_type=None,
    temperature=None,
):
    model = _normalize_gemini_model(provider_config["model"])
    url = f"{provider_config['base_url']}/models/{model}:generateContent?key={provider_config['api_key']}"
    payload = _build_gemini_payload(
        prompt,
        base64_data=base64_data,
        mime_type=mime_type,
        response_mime_type=response_mime_type,
        temperature=temperature,
    )

    result_text, usage_data, raw_response, last_error = send_ai_post_request(
        url, {"Content-Type": "application/json"}, payload, _extract_gemini_response
    )
    return build_ai_response(provider_config, model, result_text, usage_data, raw_response, last_error)
