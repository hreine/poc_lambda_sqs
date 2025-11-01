import os
from fpdf import FPDF

class PdfGenerationError(Exception):
    """Excepción personalizada para errores en la generación de PDF."""
    pass

class PdfService:
    """
    Contiene la lógica de negocio para crear un PDF a partir de datos.
    """
    def __init__(self, storage_adapter):
        self.storage_adapter = storage_adapter

    def _generate_pdf_content(self, data: dict) -> FPDF:
        """Genera el contenido del PDF."""
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        for key, value in data.items():
            pdf.cell(200, 10, txt=f"{key}: {value}", ln=True, align='L')
        return pdf

    def create_and_store_pdf(self, data: dict):
        """
        Orquesta la creación, guardado temporal y almacenamiento final del PDF.
        """
        organization_id = data.get('OrganizationId')
        if not organization_id:
            raise PdfGenerationError("El campo 'OrganizationId' es requerido en los datos.")

        try:
            pdf_content = self._generate_pdf_content(data)
            
            # Usamos el directorio /tmp que es escribible en AWS Lambda
            temp_pdf_path = f"/tmp/{organization_id}.pdf"
            pdf_content.output(temp_pdf_path)

            s3_key = f"pdfs/{organization_id}.pdf"
            self.storage_adapter.upload_file(
                local_path=temp_pdf_path,
                s3_key=s3_key
            )
            
            print(f"PDF generado y subido a S3: {s3_key}")

        except Exception as e:
            # Envolvemos la excepción para dar más contexto.
            raise PdfGenerationError(f"No se pudo crear o guardar el PDF para OrganizationId '{organization_id}': {e}")
        finally:
            # Aseguramos la limpieza del archivo temporal
            if 'temp_pdf_path' in locals() and os.path.exists(temp_pdf_path):
                os.remove(temp_pdf_path)