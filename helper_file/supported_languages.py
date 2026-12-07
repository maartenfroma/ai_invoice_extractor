
OCR_COUNTRIES = {
    
    "Nederland": "nl",
    "België": "nl",
    "Verenigd Koninkrijk": "en",
    "Verenigde Staten": "en",
    "Duitsland": "de",
    "Frankrijk": "fr",
    "Spanje": "es",
    "Italië": "it"
}
    

def get_ocr_list()->list:
    
    unique=set()
    
    
    for country_code in OCR_COUNTRIES.values():
        
        unique.add(country_code)
    
    
    # Convert the set of unique country codes to a list and return it
    list_countries = list(unique)
    
    return (list_countries)