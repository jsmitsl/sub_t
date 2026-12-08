
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import threading
import queue

from backend.transcribir import transcribe_file


class WhisperApp:

    def __init__(self, root):

        self.root = root

        self.root.title("Whisper - Transcriptor de Audio")
        self.root.geometry("750x650")
        self.root.resizable(False, False)

        # Comunicación entre hilo secundario e interfaz
        self.message_queue = queue.Queue()

        self.is_running = False

        # Variables de interfaz
        self.audio_path = tk.StringVar()
        self.output_dir = tk.StringVar()

        self.model = tk.StringVar(value="base")
        self.language = tk.StringVar(value="Automático")
        self.output_format = tk.StringVar(value="txt")

        self.create_interface()

    def create_interface(self):

        # Título
        title = ttk.Label(
            self.root,
            text="TRANSCRIPTOR DE AUDIO",
            font=("Arial", 18, "bold")
        )

        title.pack(pady=20)

        # Archivo de audio (Entrada y botón de examinar)
        frame_audio = ttk.LabelFrame(
            self.root,
            text="Archivo de audio",
            padding=10
        )

        frame_audio.pack(
            fill="x",
            padx=20,
            pady=10
        )

        ttk.Entry(
            frame_audio,
            textvariable=self.audio_path,
            width=58
        ).pack(side="left", padx=5)

        ttk.Button(
            frame_audio,
            text="Examinar",
            command=self.select_audio
        ).pack(side="left")

        # Configuración
        frame_config = ttk.LabelFrame(
            self.root,
            text="Configuración de transcripción",
            padding=15
        )

        frame_config.pack(
            fill="x",
            padx=20,
            pady=10
        )

        # Modelo
        ttk.Label(
            frame_config,
            text="Modelo Whisper:"
        ).grid(row=0, column=0, sticky="w", pady=8)

        model_combo = ttk.Combobox(
            frame_config,
            textvariable=self.model,
            values=["tiny", "base", "small", "medium", "large"],
            state="readonly",
            width=18
        )

        model_combo.grid(row=0, column=1, sticky="w")

        # Idioma
        ttk.Label(
            frame_config,
            text="Idioma:"
        ).grid(row=1, column=0, sticky="w", pady=8)

        language_combo = ttk.Combobox(
            frame_config,
            textvariable=self.language,
            values=[
                "Automático",
                "Español",
                "Inglés",
                "Francés",
                "Alemán",
                "Italiano",
                "Portugués",
                "Chino",
                "Japonés"
            ],
            state="readonly",
            width=18
        )

        language_combo.grid(row=1, column=1, sticky="w")

        # Formato
        ttk.Label(
            frame_config,
            text="Formato de salida:"
        ).grid(row=2, column=0, sticky="w", pady=8)

        format_combo = ttk.Combobox(
            frame_config,
            textvariable=self.output_format,
            values=["txt", "json", "srt", "vtt"],
            state="readonly",
            width=18
        )

        format_combo.grid(row=2, column=1, sticky="w")

        # Directorio de salida
        ttk.Label(
            frame_config,
            text="Directorio de salida:"
        ).grid(row=3, column=0, sticky="w", pady=8)

        ttk.Entry(
            frame_config,
            textvariable=self.output_dir,
            width=30
        ).grid(row=3, column=1, sticky="w")

        ttk.Button(
            frame_config,
            text="Examinar",
            command=self.select_output_dir
        ).grid(row=3, column=2, padx=5)

        # Botón de transcripción
        self.btn_transcribe = ttk.Button(
            self.root,
            text="Iniciar transcripción",
            command=self.start_transcription
        )

        self.btn_transcribe.pack(pady=15)

        # Barra de progreso
        self.progress = ttk.Progressbar(
            self.root,
            mode="indeterminate",
            length=400
        )

        self.progress.pack(pady=5)

        # Estado
        self.status = ttk.Label(
            self.root,
            text="Esperando archivo de audio..."
        )

        self.status.pack(pady=5)

        # Área de resultados
        frame_results = ttk.LabelFrame(
            self.root,
            text="Resultados",
            padding=10
        )

        frame_results.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        self.results = tk.Text(
            frame_results,
            height=8,
            width=70,
            state="disabled",
            wrap="word"
        )

        self.results.pack(fill="both", expand=True)

    # Seleccionar archivo
    def select_audio(self):

        filename = filedialog.askopenfilename(
            title="Seleccionar archivo de audio",
            filetypes=[
                ("Archivos de audio",
                 "*.mp3 *.wav *.m4a *.flac *.ogg *.aac"),
                ("Todos los archivos", "*.*")
            ]
        )

        if filename:
            self.audio_path.set(filename)

    # Seleccionar directorio
    def select_output_dir(self):

        directory = filedialog.askdirectory(
            title="Seleccionar directorio de salida"
        )

        if directory:
            self.output_dir.set(directory)

    # Mostrar mensajes
    def show_result(self, text):

        self.results.config(state="normal")

        self.results.insert("end", text + "\n")

        self.results.see("end")

        self.results.config(state="disabled")

    # Iniciar proceso
    def start_transcription(self):

        audio = self.audio_path.get()

        if not audio:
            messagebox.showwarning(
                "Atención",
                "Selecciona un archivo de audio."
            )
            return

        if not Path(audio).is_file():
            messagebox.showerror(
                "Error",
                "El archivo seleccionado no existe."
            )
            return

        if self.is_running:
            return

        # Obtener parámetros
        model = self.model.get()

        language = self.language.get()

        if language == "Automático":
            language = None
        else:
            language_codes = {
                "Español": "es",
                "Inglés": "en",
                "Francés": "fr",
                "Alemán": "de",
                "Italiano": "it",
                "Portugués": "pt",
                "Chino": "zh",
                "Japonés": "ja"
            }

            language = language_codes.get(language)

        output_format = self.output_format.get()

        output_dir = self.output_dir.get() or None

        # Bloquear botón
        self.is_running = True

        self.btn_transcribe.config(state="disabled")

        self.status.config(
            text="Procesando audio..."
        )

        self.progress.start(10)

        self.show_result("Iniciando transcripción...")

        # Ejecutar en segundo plano
        thread = threading.Thread(
            target=self.transcription_worker,
            args=(
                audio,
                model,
                language,
                output_format,
                output_dir
            ),
            daemon=True
        )

        thread.start()

        # Consultar mensajes del hilo
        self.root.after(100, self.process_queue)

    # Hilo secundario
    def transcription_worker(
        self,
        audio,
        model,
        language,
        output_format,
        output_dir
    ):

        try:

            result = transcribe_file(
                audio_path=audio,
                model_size=model,
                language=language,
                output_format=output_format,
                output_dir=output_dir
            )

            self.message_queue.put(
                ("success", result)
            )

        except Exception as error:

            self.message_queue.put(
                ("error", str(error))
            )

    # Procesar mensajes en el hilo principal
    def process_queue(self):

        try:

            while True:

                message_type, data = (
                    self.message_queue.get_nowait()
                )

                if message_type == "success":

                    self.transcription_finished(data)

                elif message_type == "error":

                    self.transcription_error(data)

        except queue.Empty:
            pass

        if self.is_running:
            self.root.after(100, self.process_queue)

    # Transcripción terminada
    def transcription_finished(self, result):

        self.progress.stop()

        self.is_running = False

        self.btn_transcribe.config(state="normal")

        self.status.config(
            text="Transcripción completada."
        )

        self.show_result("Transcripción finalizada.")

        self.show_result(
            f"Idioma detectado: {result['language']}"
        )

        self.show_result(
            f"Duración: {result['duration']:.2f} segundos"
        )

        self.show_result(
            f"Archivo generado: {result['output_path']}"
        )

        messagebox.showinfo(
            "Proceso terminado",
            "La transcripción se realizó correctamente."
        )

    # Error durante la transcripción
    def transcription_error(self, error):

        self.progress.stop()

        self.is_running = False

        self.btn_transcribe.config(state="normal")

        self.status.config(
            text="Error durante la transcripción."
        )

        self.show_result(f"ERROR: {error}")

        messagebox.showerror(
            "Error",
            error
        )
