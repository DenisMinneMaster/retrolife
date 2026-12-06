from models.person_life import PersonLife

person = PersonLife.loadfile("PERSON_002.json")

print(person.identity.full_name)
print(person.residence.current_address.city)
#print(person.family.children[0].person_id)

# Description complète
print(person.get_full_description())

# Sauvegarde
person.savefile("PERSON_002_COPY.json")
