import boto3

class S3Adapter:
    """
    Adaptador para interactuar con el servicio S3 de AWS.
    Este es un 'adaptador secundario' en la arquitectura hexagonal.
    """
    def __init__(self, bucket_name: str):
        self.s3_client = boto3.client('s3')
        self.bucket_name = bucket_name

    def upload_file(self, local_path: str, s3_key: str):
        """
        Sube un archivo local a un bucket de S3.
        """
        self.s3_client.upload_file(local_path, self.bucket_name, s3_key)