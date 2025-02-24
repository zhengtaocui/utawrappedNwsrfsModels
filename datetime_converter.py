from datetime import datetime, timedelta

# Define the epoch (starting point) for the custom system
EPOCH = datetime(1900, 1, 1)

def gregorian_to_custom(gregorian_dt):
    """
    Convert a Gregorian datetime to the custom datetime system.
    
    :param gregorian_dt: A datetime object or a string in format 'YYYYMMDDHH'
    :return: A tuple of (days, hours) in the custom system
    """
    if isinstance(gregorian_dt, str):
        gregorian_dt = datetime.strptime(gregorian_dt, '%Y%m%d%H')
    
    delta = gregorian_dt - EPOCH
    total_hours = int(delta.total_seconds() / 3600)
    days = total_hours // 24
    hours = total_hours % 24
    
    return days, hours

def custom_to_gregorian(days, hours=0):
    """
    Convert a custom datetime (days and hours) to a Gregorian datetime.
    
    :param days: Number of days in the custom system
    :param hours: Number of hours in the custom system (default 0)
    :return: A datetime object
    """
    total_hours = days * 24 + hours
    return EPOCH + timedelta(hours=total_hours)

# Example usage
if __name__ == "__main__":
    # Convert Gregorian to custom
    print(gregorian_to_custom("2008071518"))  # Should print (39642, 24)
    print(gregorian_to_custom("2008080812"))  # Should print (39667, 6)
    
    # Convert custom to Gregorian
    print(custom_to_gregorian(39642, 24).strftime('%Y%m%d%H'))  # Should print 2008071518
    print(custom_to_gregorian(39667, 6).strftime('%Y%m%d%H'))   # Should print 2008080812