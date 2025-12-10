"""
Script to populate Activities and ActDescriptionOptions tables
Run this script by going into the django shell (python manage.py) and running:

from activities.populate_activities import main
main()
"""

import os
import django

from activities.models import Activities, ActDescriptionOptions

def populate_activities():
    """Create all activities organized by topic"""
    
    activities_data = [
        # Transit
        ('Walking', 'Transit'),
        ('Drove', 'Transit'),
        ('Rode the bus/train/plane', 'Transit'),
        ('Ride Share/Carpooled', 'Transit'),
        ('Rode bicycle/scooter/roller blades/other', 'Transit'),
        
        # Water Usage
        ('Ran Sink', 'Water Usage'),
        ('Showered', 'Water Usage'),
        ('Dishwasher Ran', 'Water Usage'),
        
        # Waste Management
        ('Recycled plastic/metal/glass/cardboard', 'Waste Management'),
        ('Reused item', 'Waste Management'),
        
        # Energy Usage
        ('Lights on', 'Energy Usage'),
        ('Heating/Cooling Used', 'Energy Usage'),
        
        # Food Waste
        ('Meat Consumed', 'Food Waste'),
        ('Food Composted', 'Food Waste'),
    ]
    
    created_activities = {}
    
    for title, topic in activities_data:
        activity, created = Activities.objects.get_or_create(
            title=title,
            topic=topic
        )
        created_activities[title] = activity
        status = "Created" if created else "Already exists"
        print(f"{status}: {title} (Topic: {topic}, ID: {activity.id})")
    
    return created_activities


def populate_description_options(activities):
    """Create description options for each activity"""
    
    # Map activity titles to their description options
    descriptions_map = {
        'Rode the bus/train/plane': ['feet', 'yards', 'miles', 'meters', 'kilometers'],
        'Drove': ['feet', 'yards', 'miles', 'meters', 'kilometers'],
        'Ride Share/Carpooled': ['feet', 'yards', 'miles', 'meters', 'kilometers'],
        'Rode bicycle/scooter/roller blades/other': ['feet', 'yards', 'miles', 'meters', 'kilometers'],
        'Walking': ['feet', 'yards', 'miles', 'meters', 'kilometers'],
        'Ran Sink': ['seconds', 'minutes'],
        'Showered': ['minutes', 'hours'],
        'Dishwasher Ran': ['times in day'],
        'Recycled plastic/metal/glass/cardboard': ['total items'],
        'Reused item': ['total items'],
        'Lights on': ['minutes', 'hours'],
        'Heating/Cooling Used': ['BTUs'],
        'Meat Consumed': ['grams', 'kilograms'],
        'Food Composted': ['cubic meters', 'cubic liters'],
    }
    
    print("\n--- Creating Description Options ---")
    
    for activity_title, descriptions in descriptions_map.items():
        if activity_title not in activities:
            print(f"Warning: Activity '{activity_title}' not found!")
            continue
        
        activity = activities[activity_title]
        
        for description in descriptions:
            desc_option, created = ActDescriptionOptions.objects.get_or_create(
                activity=activity,
                description=description
            )
            status = "Created" if created else "Already exists"
            print(f"{status}: {description} for {activity_title} (ID: {desc_option.id})")


def main():
    print("=== Starting Database Population ===\n")
    
    # Step 1: Create activities
    print("--- Creating Activities ---")
    activities = populate_activities()
    
    # Step 2: Create description options
    populate_description_options(activities)
    
    print("\n=== Database Population Complete ===")
    print(f"Total Activities: {Activities.objects.count()}")
    print(f"Total Description Options: {ActDescriptionOptions.objects.count()}")


if __name__ == '__main__':
    main()