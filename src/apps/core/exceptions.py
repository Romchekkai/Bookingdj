import structlog
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = structlog.get_logger(__name__)


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)  # сначала даём DRF попробовать обработать штатно

    view = context.get('view')
    view_name = view.__class__.__name__ if view else 'unknown'

    if response is not None:
        # DRF сам понял, что это за ошибка (ValidationError, Http404 и т.д.)
        logger.warning(
            "handled_exception",
            view=view_name,
            status_code=response.status_code,
            detail=response.data,
        )
        return response

    logger.critical(
        "unhandled_exception",
        view=view_name,
        error=str(exc),
        exc_info=True,
    )
    return Response(
        {"detail": "Внутренняя ошибка сервера"},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )