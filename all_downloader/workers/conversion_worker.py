"""Background worker thread for FFmpeg conversion and media processing."""

from PySide6.QtCore import Signal
from all_downloader.workers.base_worker import BaseWorker
from all_downloader.core.converter.ffmpeg_engine import MediaConverterEngine


class ConversionWorker(BaseWorker):
    """Background worker for FFmpeg conversions without freezing Qt UI."""

    conversion_completed = Signal(str)  # output_file
    conversion_failed = Signal(str)     # error_message

    def __init__(
        self,
        task_type: str,  # "convert", "trim", "frame"
        input_file: str,
        output_file: str,
        start_time: str = "00:00:00",
        end_time: str = "00:00:10",
        converter_engine: MediaConverterEngine | None = None,
        parent=None,
    ):
        super().__init__(parent)
        self.task_type = task_type
        self.input_file = input_file
        self.output_file = output_file
        self.start_time = start_time
        self.end_time = end_time
        self.engine = converter_engine or MediaConverterEngine()

    def run(self):
        self.started.emit()
        try:
            res_file = self.output_file
            if self.task_type == "convert":
                res_file = self.engine.convert_format(self.input_file, self.output_file)
            elif self.task_type == "trim":
                res_file = self.engine.trim(self.input_file, self.output_file, self.start_time, self.end_time)
            elif self.task_type == "frame":
                res_file = self.engine.extract_single_frame(self.input_file, self.output_file, self.start_time)
            
            if not self.is_cancelled():
                self.conversion_completed.emit(res_file)

        except Exception as err:
            if not self.is_cancelled():
                self.conversion_failed.emit(str(err))
                self.error.emit(str(err))
        finally:
            self.finished.emit()
