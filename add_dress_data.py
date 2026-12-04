# add_dress_data.py
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Style.settings')
django.setup()

from stitch_style.models import DressCategory, FabricType

def add_dress_categories():
    """Add dress categories to database"""
    print("Adding dress categories...")
    
    categories = [
        # Men's Wear
        {'name': 'SHIRT', 'base_price': 500, 'description': 'Formal or casual shirt'},
        {'name': 'PANT', 'base_price': 600, 'description': 'Formal trousers or casual pants'},
        {'name': 'SUIT', 'base_price': 3000, 'description': '2-piece suit (coat + pant)'},
        {'name': 'BLAZER', 'base_price': 2500, 'description': 'Single blazer/coat'},
        {'name': 'SHERWANI', 'base_price': 5000, 'description': 'Traditional sherwani for weddings'},
        {'name': 'KURTA', 'base_price': 800, 'description': 'Traditional kurta'},
        {'name': 'PYJAMA', 'base_price': 400, 'description': 'Traditional pyjama'},
        {'name': 'DHOTI', 'base_price': 350, 'description': 'Traditional dhoti'},
        {'name': 'NEHRU_JACKET', 'base_price': 1500, 'description': 'Nehru jacket for ethnic wear'},
        {'name': 'WAISTCOAT', 'base_price': 1200, 'description': 'Waistcoat/vest'},
        {'name': 'JEANS', 'base_price': 700, 'description': 'Denim jeans'},
        {'name': 'SHORTS', 'base_price': 400, 'description': 'Casual shorts'},
        {'name': 'JACKET', 'base_price': 2000, 'description': 'Casual or leather jacket'},
        {'name': 'HOODIE', 'base_price': 1200, 'description': 'Hooded sweatshirt'},
        
        # Women's Wear
        {'name': 'SALWAR_SUIT', 'base_price': 1500, 'description': 'Salwar kameez with dupatta'},
        {'name': 'CHURIDAR', 'base_price': 800, 'description': 'Churidar with kurti'},
        {'name': 'LEHENGA', 'base_price': 4500, 'description': 'Lehenga choli'},
        {'name': 'GOWN', 'base_price': 4000, 'description': 'Evening or wedding gown'},
        {'name': 'SARE', 'base_price': 300, 'description': 'Saree blouse stitching'},
        {'name': 'FROK', 'base_price': 900, 'description': 'Girls frock'},
        {'name': 'KURTI', 'base_price': 600, 'description': 'Women\'s kurti'},
        {'name': 'PALAZZO', 'base_price': 700, 'description': 'Palazzo pants'},
        {'name': 'TOPS', 'base_price': 400, 'description': 'Casual tops'},
        {'name': 'SKIRT', 'base_price': 500, 'description': 'Skirt'},
        {'name': 'PLAZO_SUIT', 'base_price': 1800, 'description': 'Plazo suit set'},
        
        # Ethnic Wear
        {'name': 'PATHANI_SUIT', 'base_price': 2800, 'description': 'Pathani suit'},
        {'name': 'INDOWESTERN', 'base_price': 2000, 'description': 'Indo-western fusion'},
        {'name': 'ETHNIC', 'base_price': 1200, 'description': 'General ethnic wear'},
        {'name': 'WESTERN', 'base_price': 1500, 'description': 'General western wear'},
        
        # Kids Wear
        {'name': 'KIDS_SHIRT', 'base_price': 350, 'description': 'Kids shirt'},
        {'name': 'KIDS_PANT', 'base_price': 400, 'description': 'Kids pant'},
        {'name': 'KIDS_KURTA', 'base_price': 500, 'description': 'Kids kurta'},
        {'name': 'KIDS_FROK', 'base_price': 600, 'description': 'Kids frock'},
        
        # Accessories
        {'name': 'NECKTIE', 'base_price': 200, 'description': 'Necktie'},
        {'name': 'BOWTIE', 'base_price': 150, 'description': 'Bow tie'},
        {'name': 'POCKET_SQUARE', 'base_price': 100, 'description': 'Pocket square'},
        {'name': 'CUFFLINKS', 'base_price': 100, 'description': 'Cufflinks attachment'},
        
        # Other
        {'name': 'UNIFORM', 'base_price': 1000, 'description': 'School or corporate uniform'},
        {'name': 'SPORTS_WEAR', 'base_price': 800, 'description': 'Sports jersey or tracksuit'},
        {'name': 'CUSTOM', 'base_price': 1000, 'description': 'Custom design'},
        {'name': 'OTHER', 'base_price': 800, 'description': 'Other items'},
    ]
    
    for cat in categories:
        obj, created = DressCategory.objects.get_or_create(
            name=cat['name'],
            defaults={
                'base_price': cat['base_price'],
                'description': cat.get('description', '')
            }
        )
        if created:
            print(f"  ✓ Created: {cat['name']} - ₹{cat['base_price']}")
        else:
            print(f"  • Already exists: {cat['name']}")

def add_fabric_types():
    """Add fabric types to database"""
    print("\nAdding fabric types...")
    
    fabrics = [
        # Natural Fabrics
        {'name': 'COTTON', 'price_multiplier': 1.0, 'description': '100% Cotton - Comfortable and breathable'},
        {'name': 'SILK', 'price_multiplier': 2.5, 'description': 'Pure Silk - Luxurious and shiny'},
        {'name': 'LINEN', 'price_multiplier': 1.8, 'description': 'Linen - Lightweight and crisp'},
        {'name': 'WOOL', 'price_multiplier': 2.0, 'description': 'Wool - Warm and durable'},
        {'name': 'CASHMERE', 'price_multiplier': 3.5, 'description': 'Cashmere - Ultra soft and warm'},
        {'name': 'VELVET', 'price_multiplier': 3.0, 'description': 'Velvet - Rich and plush'},
        {'name': 'DENIM', 'price_multiplier': 1.3, 'description': 'Denim - Durable casual fabric'},
        {'name': 'CHIFFON', 'price_multiplier': 1.5, 'description': 'Chiffon - Sheer and flowy'},
        {'name': 'GEORGETTE', 'price_multiplier': 1.4, 'description': 'Georgette - Flowing fabric'},
        {'name': 'CREPE', 'price_multiplier': 1.3, 'description': 'Crepe - Textured finish'},
        {'name': 'SATIN', 'price_multiplier': 1.6, 'description': 'Satin - Smooth and glossy'},
        {'name': 'BROCADE', 'price_multiplier': 2.2, 'description': 'Brocade - Embroidered pattern'},
        {'name': 'JUTE', 'price_multiplier': 1.1, 'description': 'Jute - Eco-friendly rustic'},
        {'name': 'BAMBOO', 'price_multiplier': 1.4, 'description': 'Bamboo - Sustainable soft'},
        
        # Synthetic Fabrics
        {'name': 'POLYESTER', 'price_multiplier': 0.8, 'description': 'Polyester - Durable and wrinkle-free'},
        {'name': 'NYLON', 'price_multiplier': 0.9, 'description': 'Nylon - Strong and elastic'},
        {'name': 'RAYON', 'price_multiplier': 1.1, 'description': 'Rayon - Soft and breathable'},
        {'name': 'ACRYLIC', 'price_multiplier': 0.9, 'description': 'Acrylic - Wool-like synthetic'},
        {'name': 'SPANDEX', 'price_multiplier': 1.2, 'description': 'Spandex/Lycra - Stretchy'},
        
        # Blends
        {'name': 'COTTON_POLYESTER', 'price_multiplier': 1.0, 'description': 'Cotton-Polyester Blend'},
        {'name': 'COTTON_SILK', 'price_multiplier': 2.0, 'description': 'Cotton-Silk Blend'},
        {'name': 'WOOL_BLEND', 'price_multiplier': 1.5, 'description': 'Wool Blend'},
        {'name': 'LINEN_COTTON', 'price_multiplier': 1.4, 'description': 'Linen-Cotton Blend'},
        {'name': 'BLEND', 'price_multiplier': 1.2, 'description': 'General Blended Fabric'},
        
        # Traditional Indian Fabrics
        {'name': 'BANARASI', 'price_multiplier': 3.0, 'description': 'Banarasi Silk - Traditional'},
        {'name': 'KANCHIPURAM', 'price_multiplier': 3.2, 'description': 'Kanchipuram Silk'},
        {'name': 'PATOLA', 'price_multiplier': 2.8, 'description': 'Patola Silk'},
        {'name': 'CHANDERI', 'price_multiplier': 2.0, 'description': 'Chanderi Silk'},
        {'name': 'MAHESHWARI', 'price_multiplier': 1.9, 'description': 'Maheshwari Cotton'},
        {'name': 'KOTA_DORIA', 'price_multiplier': 1.5, 'description': 'Kota Doria Cotton'},
        {'name': 'BAGRU', 'price_multiplier': 1.6, 'description': 'Bagru Print'},
        {'name': 'AJRAKH', 'price_multiplier': 1.7, 'description': 'Ajrakh Print'},
        {'name': 'IKAT', 'price_multiplier': 1.8, 'description': 'Ikat Fabric'},
        {'name': 'PHULKARI', 'price_multiplier': 2.0, 'description': 'Phulkari Embroidered'},
        
        # Specialty Fabrics
        {'name': 'ORGANZA', 'price_multiplier': 2.0, 'description': 'Organza - Stiff transparent'},
        {'name': 'TULLE', 'price_multiplier': 1.5, 'description': 'Tulle - Net fabric'},
        {'name': 'LACE', 'price_multiplier': 1.8, 'description': 'Lace Fabric'},
        {'name': 'SEQUIN', 'price_multiplier': 2.5, 'description': 'Sequin Work Fabric'},
        {'name': 'EMBROIDERED', 'price_multiplier': 2.2, 'description': 'Pre-embroidered Fabric'},
        {'name': 'LEATHER', 'price_multiplier': 4.0, 'description': 'Leather / Faux Leather'},
        {'name': 'SUEDE', 'price_multiplier': 3.5, 'description': 'Suede Fabric'},
        
        # Other
        {'name': 'OTHER', 'price_multiplier': 1.0, 'description': 'Other fabric type'},
    ]
    
    for fab in fabrics:
        obj, created = FabricType.objects.get_or_create(
            name=fab['name'],
            defaults={
                'price_multiplier': fab['price_multiplier'],
                'description': fab.get('description', ''),
                'is_active': True
            }
        )
        if created:
            print(f"  ✓ Created: {fab['name']} - {fab['price_multiplier']}x multiplier")
        else:
            print(f"  • Already exists: {fab['name']}")

if __name__ == "__main__":
    print("="*60)
    print("ADDING DRESS CATEGORIES AND FABRIC TYPES")
    print("="*60)
    
    add_dress_categories()
    add_fabric_types()
    
    print("\n" + "="*60)
    print("VERIFICATION")
    print("="*60)
    
    # Count and display results
    dress_count = DressCategory.objects.count()
    fabric_count = FabricType.objects.count()
    
    print(f"\nTotal Dress Categories: {dress_count}")
    print(f"Total Fabric Types: {fabric_count}")
    
    print("\nFirst 10 Dress Categories:")
    for cat in DressCategory.objects.all()[:10]:
        print(f"  • {cat.get_name_display()} - ₹{cat.base_price}")
    
    print("\nFirst 10 Fabric Types:")
    for fab in FabricType.objects.all()[:10]:
        print(f"  • {fab.get_name_display()} - {fab.price_multiplier}x multiplier")
    
    print("\n" + "="*60)
    print("DATA ADDED SUCCESSFULLY!")
    print("="*60)