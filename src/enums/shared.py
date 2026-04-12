from enum import Enum
class SharedMessages(Enum):
    INTERNAL_SERVER_ERROR = "Something went wrong, please try again later."
    FAILED_OPERATION = "The operation was failed."   
    SUCCESSFUL_OPERATION = "The operation was successful." 