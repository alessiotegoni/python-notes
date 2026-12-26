from folium import folium


azores = folium.Map(location=(38, -27), zoom_start=6)
print(folium.__file__)

# Il tipo dell'oggetto viene
# dal nome del file dove vive la classe
print(type(azores)) # <class 'folium.folium.Map'>


# Queste sono tutte shortcut.
# Dietro le quinte python utilizza
# i vari costruttori

number = 5
# number = int(5)

string = "hi"
# string = str("hi")

trople = (1, 6)
# trople = tuple((1, 6))

