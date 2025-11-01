# POC Lambda SQS

Este proyecto es una prueba de concepto (POC) que demuestra una canalización de procesamiento de datos sin servidor construida con el Modelo de Aplicación sin Servidor de AWS (SAM). El propósito principal es leer un archivo CSV de un bucket de S3, procesar cada fila y generar un archivo PDF para cada una en otro bucket de S3.

La canalización consta de los siguientes componentes:

*   **S3 Input Bucket:** Un bucket de S3 para cargar el archivo CSV de entrada.
*   **Función Lambda Productora:** Se activa cuando se carga un archivo CSV en el bucket de entrada. Lee el archivo, formatea cada fila en una estructura JSON y envía cada fila como un mensaje a una cola SQS.
*   **Cola SQS:** Una cola que desacopla las funciones productora y receptora, asegurando un procesamiento de mensajes fiable.
*   **Función Lambda Receptora:** Se activa por los mensajes en la cola SQS. Procesa cada mensaje generando una carta de presentación de productos en formato PDF para cada cliente recibido y lo guarda en el bucket de salida.
*   **S3 Output Bucket:** Un bucket de S3 para almacenar los archivos PDF generados.

## Prerrequisitos

Asegúrese de tener instalados los siguientes programas:

*   [AWS CLI](https://aws.amazon.com/cli/)
*   [AWS SAM CLI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/serverless-sam-cli-install.html)
*   [Docker](https://www.docker.com/products/docker-desktop)

## Instalación y Despliegue

1.  **Construir la aplicación SAM:**

    ```bash
    sam build
    ```

2.  **Desplegar la aplicación en AWS:**

    ```bash
    sam deploy --guided
    ```

    Siga las instrucciones en pantalla. Cuando se le solicite, puede aceptar los valores predeterminados. Esto aprovisionará todos los recursos de AWS definidos en el archivo `template.yaml`.

## Uso

1.  **Subir el archivo de entrada:**

    Una vez que la pila de AWS CloudFormation se haya implementado correctamente, vaya a la consola de AWS y busque el bucket de S3 de entrada. El nombre del bucket será similar a `poc-lambda-sqs-input-bucket-xxxxxxxxxxxx`.

    Suba el archivo `Organization_v3.csv` (ubicado en la carpeta `events`) a este bucket.

2.  **Verificar la salida:**

    Después de que la función productora se haya ejecutado, la función receptora comenzará a procesar los mensajes de la cola SQS. Vaya al bucket de S3 de salida (`poc-lambda-sqs-output-bucket-xxxxxxxxxxxx`) para ver los archivos PDF generados.

## Pruebas Locales

Puede probar las funciones Lambda localmente utilizando la CLI de SAM.

**Invocar la Función Productora localmente:**

```bash
sam local invoke ProducerFunction -e events/producer_event.json
```

**Iniciar la API localmente (si tuviera una):**

```bash
sam local start-api
```

## Estructura del Proyecto

```
.
├── src
│   ├── producer
│   │   └── main.py         # Código de la función Lambda productora
│   └── receiver
│       ├── main.py         # Código de la función Lambda receptora
│       ├── pdf_service.py  # Lógica para crear el PDF
│       └── s3_adapter.py   # Adaptador para interactuar con S3
├── template.yaml           # Plantilla de AWS SAM
├── README.md               # Este archivo
...
```

## Limpieza

Para eliminar todos los recursos creados por este proyecto, elimine la pila de AWS CloudFormation:

```bash
aws cloudformation delete-stack --stack-name <nombre-de-la-pila>
```

Reemplace `<nombre-de-la-pila>` con el nombre que le dio a la pila durante el proceso de `sam deploy`.
