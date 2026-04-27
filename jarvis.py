from jarvis_app import JarvisAssistant, __version__


def main() -> None:
    assistant = JarvisAssistant(name="Jarvis")
    print(f"Starting Jarvis {__version__}")
    assistant.run()


if __name__ == "__main__":
    main()
