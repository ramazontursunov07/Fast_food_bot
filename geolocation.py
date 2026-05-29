from geopy.geocoders import Nominatim


def location_name(latitude, longitude):
    geocoder = Nominatim(user_agent='my_app')
    location = geocoder.reverse(f"{latitude},{longitude}")
    return location.address
