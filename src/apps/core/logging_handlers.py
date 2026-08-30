import logging

import structlog


class DatabaseLogHandler(logging.Handler):
    def emit(self, record):
        from apps.core.models import LogEntry

        try:
            # ProcessorFormatter кладёт весь structlog-словарь события в record.msg,
            # если формат handler'а — KeyValueRenderer или аналогичный "raw" рендерер
            event_dict = getattr(record, 'msg', {})

            if isinstance(event_dict, dict):
                event = event_dict.pop('event', '')
                level = event_dict.pop('level', record.levelname)
                logger_name = event_dict.pop('logger', record.name)
                extra_data = event_dict  # всё, что осталось — доп. поля (booking_id, error и т.д.)
            else:
                # fallback, если что-то залогировано не через structlog
                event = str(event_dict)
                level = record.levelname
                logger_name = record.name
                extra_data = {}

            LogEntry.objects.create(
                level=level.upper(),
                logger_name=logger_name,
                event=event,
                extra_data=extra_data,
            )
        except Exception:
            self.handleError(record)