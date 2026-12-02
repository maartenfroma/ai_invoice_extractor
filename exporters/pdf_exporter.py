import pandas as pd
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib import styles
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph
)

from reportlab.lib.styles import (
    getSampleStyleSheet
)

class PdfExporter:

    def __init__(self, dataframe: pd.DataFrame):

        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Expected a pandas DataFrame")

        self.dataframe = dataframe

    def export(self) -> bytes:

        output = BytesIO()
        
        
        doc = SimpleDocTemplate(
            output,
            pagesize=A4
        )
        
        # Kopie van dataframe maken
        export_df = self.dataframe.copy()

        # Technische kolommen verwijderen
        export_df = export_df.drop(
                columns=[
                    "id",
                    "account_id",
                    "supplier_vat_number",
                    "supplier_chamber_of_commerce",
                    "currency",
                    "vat_code",
                    "category",
                    "ledger_account",
                    "source_file",
                    "created_at"
                ],
                errors="ignore"
            )
        # Nederlandse kolomnamen
        export_df = export_df.rename(
            columns={
                "supplier": "Leverancier",
                "invoice_number": "Factuurnummer",
                "invoice_date": "Factuurdatum",
                "due_date": "Vervaldatum",
                "total_ex_vat": "Excl. BTW",
                "vat_amount": "BTW",
                "total_inc_vat": "Totaal",
                "booking_status": "Status",
                "confidence": "Betrouwbaarheid"
            }
        )
        
        # Kolommen in de gewenste volgorde zetten   
        export_df = export_df[
                [
                    "Leverancier",
                    "Factuurnummer",
                    "Factuurdatum",
                    "Totaal",
                    "Status"
                ]
            ]
        
        styles = getSampleStyleSheet()
        
        # Tabelgegevens opbouwen
        data = [list(export_df.columns)]

        for _, row in export_df.iterrows():

            data.append([
                    str(value) if value is not None else ""
                    for value in row
                ])
            
        # Maak een tabel van de gegevens    
        table=Table(data, repeatRows=1, colWidths=[
                                150,
                                150,
                                90,
                                70,
                                100
                            ])


        # Stel de stijl van de tabel in 
        table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

                ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                
                ("WORDWRAP", (0, 0), (-1, -1), "CJK"),

                ("ROWBACKGROUNDS",
                 (0, 1),
                 (-1, -1),
                 [colors.whitesmoke, colors.lightgrey]),

                ("FONTSIZE", (0, 0), (-1, -1), 8),

                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                
                 ("ALIGN", (3, 1), (3, -1), "RIGHT"),
            ])
        )
        
        # Bouw het PDF-document met de tabel
        doc.build([table])

        # Zet de cursor terug naar het begin van de BytesIO buffer  
        output.seek(0)

        # Haal de inhoud van de BytesIO buffer op als bytes 
        return output.getvalue()    
