import json

def parse_gedcom(file_path):
    """
    Parses a standard GEDCOM file (like those exported by RootsMagic) 
    and returns a structured dictionary of individuals and families.
    """
    individuals = {}
    families = {}
    
    current_record_id = None
    current_record_type = None
    current_event = None

    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            
            parts = line.split(' ', 2)
            level = parts[0]
            tag = parts[1] if len(parts) > 1 else ""
            value = parts[2] if len(parts) > 2 else ""

            # Level 0 indicates a new top-level record
            if level == '0':
                current_event = None # Reset event context
                
                # e.g., "0 @I1@ INDI" or "0 @F1@ FAM"
                if tag.startswith('@') and value in ('INDI', 'FAM'):
                    current_record_id = tag
                    current_record_type = value
                    
                    if current_record_type == 'INDI':
                        individuals[current_record_id] = {'id': current_record_id, 'events': {}}
                    elif current_record_type == 'FAM':
                        families[current_record_id] = {'id': current_record_id, 'children': []}
                else:
                    current_record_id = None
                    current_record_type = None
                    
            elif current_record_id:
                if level == '1':
                    current_event = None # Reset event when a new level 1 tag appears
                    
                if current_record_type == 'INDI':
                    if level == '1' and tag == 'NAME':
                        individuals[current_record_id]['name'] = value.replace('/', '').strip()
                    elif level == '1' and tag == 'SEX':
                        individuals[current_record_id]['sex'] = value
                    elif level == '1' and tag in ('BIRT', 'DEAT'):
                        current_event = tag
                        individuals[current_record_id]['events'][current_event] = {}
                    elif level == '2' and tag in ('DATE', 'PLAC') and current_event:
                        individuals[current_record_id]['events'][current_event][tag.lower()] = value
                        
                elif current_record_type == 'FAM':
                    if level == '1' and tag == 'HUSB':
                        families[current_record_id]['husband'] = value
                    elif level == '1' and tag == 'WIFE':
                        families[current_record_id]['wife'] = value
                    elif level == '1' and tag == 'CHIL':
                        families[current_record_id]['children'].append(value)
                    elif level == '1' and tag == 'MARR':
                        current_event = tag
                        families[current_record_id]['marriage'] = {}
                    elif level == '2' and tag in ('DATE', 'PLAC') and current_event:
                        families[current_record_id]['marriage'][tag.lower()] = value
                    
    return {
        'individuals': individuals,
        'families': families
    }

if __name__ == "__main__":
    # Example usage parsing the sample file we just created
    gedcom_file_path = "sample_family_tree.ged"
    
    try:
        parsed_data = parse_gedcom(gedcom_file_path)
        print("Successfully parsed GEDCOM file:")
        print(json.dumps(parsed_data, indent=2))
    except FileNotFoundError:
        print(f"Error: Could not find the file {gedcom_file_path}. Please ensure the path is correct.")
