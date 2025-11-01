import logging

import json
import os

from s3_adapter import S3Adapter
from pdf_service import PdfService, PdfGenerationError

logger = logging.getLogger()
logger.setLevel("INFO")

def lambda_handler(event, context):
    """
    Punto de entrada de la Lambda. Procesa los registros de SQS,
    invoca el servicio de generación de PDF y lo guarda en S3.
    """
    output_bucket = os.environ.get('OUTPUT_BUCKET')
    if not output_bucket:
        print("Error: La variable de entorno OUTPUT_BUCKET no está configurada.")
        # En un escenario real, podrías retornar un error 500 aquí.
        return {'statusCode': 500, 'body': json.dumps('Error de configuración del servidor.')}

    s3_adapter = S3Adapter(output_bucket)
    pdf_service = PdfService(storage_adapter=s3_adapter)

    for record in event['Records']:
        try:
            message_body = json.loads(record['body'])
            pdf_service.create_and_store_pdf(message_body)

        except json.JSONDecodeError as e:
            print(f"Error al decodificar el cuerpo del mensaje JSON: {e}")
            logger.error(f"Error al decodificar el cuerpo del mensaje JSON: {e}")
        except PdfGenerationError as e:
            print(f"Error al generar o guardar el PDF: {e}")
            logger.error(f"Error al generar o guardar el PDF: {e}")
        except Exception as e:
            print(f"Error inesperado procesando el registro: {e}")
            logger.error(f"Error inesperado procesando el registro: {e}")
            # En producción, se recomienda enviar mensajes fallidos a una Dead Letter Queue (DLQ).

    return {
        'statusCode': 200,
        'body': json.dumps('Procesamiento de mensajes completado.')
    }
