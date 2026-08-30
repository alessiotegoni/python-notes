import json

json_obj = '[{ "nome": "Luca", "cognome": "Rossi" }]'

# Converte da json a dict
json_to_dict = json.loads(json_obj)
print(json_to_dict)

# Converte da dict a json
# indent = formattazione
# separators = separatori key, value
# sort_keys = ordinare per alfabeto le keys
dict_to_json = json.dumps(json_to_dict, indent=4, separators=(", ", " -> "), sort_keys=True)
print(dict_to_json)
