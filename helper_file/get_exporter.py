
import pandas as pd

from exporters.json_exporter import JsonExporter
from exporters.xml_exporter import XMLExporter
from exporters.csv_exporter import CSVExporter
from exporters.pdf_exporter import PdfExporter
from exporters.excel_exporter import ExcelExporter

#  Returns an instance of the appropriate exporter class based on the exporter_type. Raises ValueError if the type is unknown.
def get_exporter(exporter_type: str, df: pd.DataFrame):
    
    #  Dictionary mapping exporter types to their corresponding classes.
    exporters={
        
        "json": JsonExporter,
        "xml": XMLExporter,
        "csv": CSVExporter,
        "pdf": PdfExporter,
        "excel": ExcelExporter,
    }
    
    #  Get the exporter class from the dictionary based on the exporter_type.
    if exporter_type.lower() in exporters:
        
        exporter_class=exporters.get(exporter_type.lower())
        
        if exporter_class is None:
            raise ValueError(f"Onbekende exporteur type: {exporter_type}")
    else:
        raise ValueError(f"Onbekende exporteur type: {exporter_type}")
        
    #  Return an instance of the exporter class initialized with the DataFrame.
    
    return exporter_class(df)
    