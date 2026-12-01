import pandas as pd
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle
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
            pagesize=landscape(A4)
        )
        
        # Voeg de rijen van de DataFrame toe aan de tabelgegevens
        data=[list(self.dataframe.columns)]
        
        # Voeg de rijen van de DataFrame toe aan de tabelgegevens
        for _, row in self.dataframe.iterrows():
            
            data.append([
                str(value) if value is not None else ""
                for value in row
            ])
        
        # Maak een tabel van de gegevens    
        table=Table(data, repeatRows=1)


        # Stel de stijl van de tabel in 
        table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

                ("GRID", (0, 0), (-1, -1), 0.5, colors.black),

                ("ROWBACKGROUNDS",
                 (0, 1),
                 (-1, -1),
                 [colors.whitesmoke, colors.lightgrey]),

                ("FONTSIZE", (0, 0), (-1, -1), 8),

                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ])
        )
        
        # Bouw het PDF-document met de tabel
        doc.build([table])

        # Zet de cursor terug naar het begin van de BytesIO buffer  
        output.seek(0)

        # Haal de inhoud van de BytesIO buffer op als bytes 
        return output.getvalue()    
