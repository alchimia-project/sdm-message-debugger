"""
File creator: Petri Kannisto, VDEh-Betriebsforschungsinstitut (BFI)
File created: May 2025
Editor(s): Petri Kannisto
"""

class User():
    """
    This is the user class required for Flask-Login. See https://flask-login.readthedocs.io/en/latest/
    """

    def __init__(self, id: str):
        self.__id = id


    def is_authenticated(self):
        """
        This property should return True if the user is authenticated, i.e. they have 
        provided valid credentials. (Only authenticated users will fulfill the criteria 
        of login_required.)
        """
        # Assuming we can safely return "true" here now that this
        # class is used only for actual users _when authenticated_.
        return True
    

    def is_active(self):
        """
        This property should return True if this is an active user - in addition to 
        being authenticated, they also have activated their account, not been suspended, 
        or any condition your application has for rejecting an account. Inactive accounts 
        may not log in (without being forced of course).
        """
        # Considering that all authenticated users are active.
        return True


    def is_anonymous(self):
        """
        This property should return True if this is an anonymous user. (Actual users 
        should return False instead.)
        """
        # About anonymous users: https://flask-login.readthedocs.io/en/latest/#anonymous-users
        return False
    

    def get_id(self):
        """
        'This method must return a str that uniquely identifies this user, and can 
        be used to load the user from the user_loader callback. Note that this 
        must be a str.'
        """
        return self.__id
    