import string

RESOURCE_NAME = "SVC_OBJECT"
PASSWORD_LENGTH = 14
specsIAL_CHARS = "!@#$%^&*()-_=+[]"
alphabet = (
    string.ascii_uppercase +
    string.ascii_lowercase +
    string.digits + 
    specsIAL_CHARS
)
