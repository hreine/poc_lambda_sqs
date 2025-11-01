.PHONY: help init test validate build package deploy local-invoke-producer local-invoke-receiver clean

help:
	@echo "Comandos disponibles:"
	@echo "  make init        - Instala las dependencias de Python para las lambdas y los tests."
	@echo "  make test        - Ejecuta las pruebas unitarias con pytest."
	@echo "  make validate    - Valida la plantilla de SAM (template.yaml)."
	@echo "  make build       - Construye los artefactos de la aplicación SAM."
	@echo "  make package     - Alias para 'make build'."
	@echo "  make deploy      - Despliega la aplicación en AWS usando un proceso guiado."
	@echo "  make local-invoke-producer  - Invoca la función Producer localmente (requiere un evento)."
	@echo "  make local-invoke-receiver  - Invoca la función Receiver localmente (requiere un evento)."
	@echo "  make clean       - Elimina los artefactos de construcción y cachés de Python."


# ====================================================================================
# INSTALACIÓN Y PRUEBAS
# ====================================================================================

init:
	@echo "Instalando dependencias para las funciones Lambda y tests..."
	# Instalar dependencias para la función productora
	pip install -r src/producer/requirements.txt
	# Instalar dependencias para la función receptora
	pip install -r src/receiver/requirements.txt
	# Instalar dependencias para las pruebas (pytest, moto, etc.)
	pip install pytest boto3 moto
	pip install awscli awscli-local aws-sam-cli aws-sam-cli-local

test:
	@echo "Ejecutando pruebas unitarias..."
	# Ejecuta pytest. Pytest encontrará automáticamente los tests en el directorio 'tests'.
	pytest -v
	
awsver:
	@echo "Revisando versiones de herramientas de AWS..."	
	aws --version		
	awslocal --version		
	sam --version		
	samlocal --version
	python --version

# ====================================================================================
# AWS SAM CLI - VALIDACIÓN Y DESPLIEGUE
# ====================================================================================

validate:
	@echo "Validando la plantilla SAM..."
	sam validate --lint

build:
	@echo "Construyendo el paquete de la aplicación SAM..."
	sam build

# 'package' es un alias común para 'build' en muchos flujos de trabajo.
package: build

deploy: build
	@echo "Desplegando la aplicación en AWS..."
	samlocal deploy


# ====================================================================================
# AWS SAM LOCAL - PRUEBAS LOCALES
# ====================================================================================

verify-infra:
	@echo "Verificacion de la infraestructura en AWS..."
	@echo "Funciones lambda..."
	awslocal lambda list-functions
	@echo "Colas..."
	awslocal sqs list-queues
	@echo "Bucket s3..."
	awslocal s3 ls


local-invoke-producer:	
	@echo "Paso 1: Subiendo archivo CSV de prueba a LocalStack S3..."
	@awslocal s3 cp events/Organization_v3.csv s3://poc-lambda-sqs-input-bucket/Organization_v3.csv
	@echo "Paso 2: Invocando la función 'Producer' localmente..."
	# Usamos el evento 'producer_event.json' que apunta al archivo que acabamos de subir.
	samlocal local invoke ProducerFunction --event events/producer_event.json
	@echo "Invocación local completada. Revisa los logs para ver los mensajes enviados a SQS."

local-invoke-receiver:
	@echo "Invocando la función 'Receiver' localmente..."
	# Reemplaza 'events/receiver_event.json' con la ruta a tu propio archivo de evento SQS
	sam local invoke ReceiverFunction --event events/receiver_event.json


# ====================================================================================
# LIMPIEZA
# ====================================================================================

clean:
	@echo "Limpiando artefactos de construcción y cachés..."
	rm -rf .aws-sam
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete