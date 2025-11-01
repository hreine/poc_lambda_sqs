import logging
import boto3
import csv
import json
import os

logger = logging.getLogger()
logger.setLevel("INFO")

def lambda_handler(event, context):
    """
    Función Lambda que se activa con un evento de S3, lee un archivo CSV,
    y envía cada fila como un mensaje a una cola SQS.
    """
    # Obtener la URL de la cola SQS de las variables de entorno
    sqs_queue_url = os.environ.get('SQS_QUEUE_URL')
    if not sqs_queue_url:
        raise ValueError("No se ha configurado la variable de entorno SQS_QUEUE_URL")

    # Obtener el bucket y la clave del evento de S3
    s3_bucket = event['Records'][0]['s3']['bucket']['name']
    s3_key = event['Records'][0]['s3']['object']['key']

    # Crear clientes de S3 y SQS
    s3_client = boto3.client('s3')
    sqs_client = boto3.client('sqs')

    try:
        # Obtener el objeto CSV de S3
        response = s3_client.get_object(Bucket=s3_bucket, Key=s3_key)
        # Leer el contenido del archivo
        csv_content = response['Body'].read().decode('utf-8').splitlines()
        
        # Procesar el archivo CSV
        csv_reader = csv.reader(csv_content)
        header = next(csv_reader)
        
        for row in csv_reader:
            message_body = dict(zip(header, row))
            sqs_client.send_message(
                QueueUrl=sqs_queue_url,
                MessageBody=json.dumps(message_body)
            )
            print(f"Mensaje enviado a SQS: {message_body}")            
            logger.info(f"Mensaje enviado a SQS: {message_body}")

        return {
            'statusCode': 200,
            'body': json.dumps('Procesamiento de CSV completado y mensajes enviados a SQS.')
        }

    except Exception as e:
        print(f"Error: {e}")
        logger.error(f"Error: {e}")
        return {
            'statusCode': 500,
            'body': json.dumps(f"Error procesando el archivo: {e}")
        }
