from app.llm.gemini_client import gemini_client

try:
    response = gemini_client.generate(
        "Reply with exactly: NEXUS GEMINI CONNECTION SUCCESSFUL"
    )

    print("\nGemini response:")
    print(response)

    print("\nSUCCESS: Gemini API is responding!")

except Exception as error:
    print("\nGEMINI API TEST FAILED:")
    print(type(error).__name__, error)
