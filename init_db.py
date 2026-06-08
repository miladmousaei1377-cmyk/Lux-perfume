"""Run once to seed database with sample data."""
from app import app, db, User, Category, Product

PRODUCTS = [
    # Women
    dict(name='Chanel No. 5', brand='Chanel', price=4500000, original_price=5200000,
         description='یک عطر کلاسیک و افسانه‌ای که از سال 1921 محبوب زنان دنیاست. ترکیبی بی‌نظیر از یاسمن، رز و وانیل که یک شخصیت قوی و اشرافی را به تصویر می‌کشد.',
         image_url='https://images.unsplash.com/photo-1541643600914-78b084683702?w=600&q=80',
         image_url_2='https://images.unsplash.com/photo-1588405748880-12d1d2a59f75?w=600&q=80',
         image_url_3='https://images.unsplash.com/photo-1592945403407-9caf930cffdf?w=600&q=80',
         gender='women', size_ml=100, rating=4.9, reviews_count=2847,
         top_note='آلدهید، پرگل', heart_note='رز، یاسمن، لیلی', base_note='وانیل، صندل، موشک',
         is_featured=True, is_bestseller=True, color_hex='#C9A96E', category_id=1),

    dict(name='Miss Dior Blooming Bouquet', brand='Dior', price=3800000, original_price=4200000,
         description='یک عطر شیرین و گل‌دار که نشان‌دهنده لطافت و ظرافت زنانه است. ترکیب پیونی، رز و مسک سفید برای بانوان مدرن.',
         image_url='https://images.unsplash.com/photo-1587017539504-67cfbddac569?w=600&q=80',
         image_url_2='https://images.unsplash.com/photo-1523293182086-7651a899d37f?w=600&q=80',
         image_url_3='https://images.unsplash.com/photo-1571781926291-c477ebfd024b?w=600&q=80',
         gender='women', size_ml=50, rating=4.7, reviews_count=1423,
         top_note='لیمو، پیونی', heart_note='رز داماسک، وایت مسک', base_note='صندل سفید، موشک',
         is_featured=True, is_new=True, color_hex='#F4B8C4', category_id=1),

    dict(name='Lancôme La Vie Est Belle', brand='Lancôme', price=3200000,
         description='یک عطر شاد و زندگی‌بخش با ترکیب ایریس، پرالین و وانیل. این عطر به معنای واقعی "زندگی زیباست" را به شما هدیه می‌دهد.',
         image_url='https://images.unsplash.com/photo-1557170334-a9632e77c6e4?w=600&q=80',
         image_url_2='https://images.unsplash.com/photo-1586495777744-4e6232bf2f52?w=600&q=80',
         image_url_3='https://images.unsplash.com/photo-1547887537-6158d64c35b3?w=600&q=80',
         gender='women', size_ml=75, rating=4.6, reviews_count=987,
         top_note='بلک‌کارنت', heart_note='ایریس، یاسمن', base_note='پرالین، وانیل، پاچولی',
         is_featured=True, color_hex='#9B59B6', category_id=1),

    dict(name='YSL Black Opium', brand='Yves Saint Laurent', price=3600000, original_price=4000000,
         description='یک عطر گرم و وسوسه‌انگیز با قلب قهوه، گل سفید و وانیل. برای زنی که جرأت می‌کند متفاوت باشد.',
         image_url='https://images.unsplash.com/photo-1575351881847-b3bf188d19aa?w=600&q=80',
         image_url_2='https://images.unsplash.com/photo-1541643600914-78b084683702?w=600&q=80',
         image_url_3='https://images.unsplash.com/photo-1588405748880-12d1d2a59f75?w=600&q=80',
         gender='women', size_ml=90, rating=4.8, reviews_count=3210,
         top_note='گلابی، کافور', heart_note='قهوه، گل بنفشه', base_note='وانیل، چوب صندل، پاچولی',
         is_featured=True, is_bestseller=True, color_hex='#2C3E50', category_id=1),

    dict(name='Gucci Bloom', brand='Gucci', price=2900000,
         description='یک بوی گل تازه و طبیعی با ترکیب نردوستاچیو، یاسمن هندی و رانانکولوس. تجربه‌ای مانند قدم زدن در باغچه‌ای پر از گل.',
         image_url='https://images.unsplash.com/photo-1592945403407-9caf930cffdf?w=600&q=80',
         image_url_2='https://images.unsplash.com/photo-1587017539504-67cfbddac569?w=600&q=80',
         image_url_3='https://images.unsplash.com/photo-1523293182086-7651a899d37f?w=600&q=80',
         gender='women', size_ml=50, rating=4.5, reviews_count=654,
         top_note='نردوستاچیو', heart_note='یاسمن هندی، رانانکولوس', base_note='مسک، صندل',
         is_new=True, color_hex='#F5CBA7', category_id=1),

    # Men
    dict(name='Sauvage Dior', brand='Dior', price=4200000, original_price=4800000,
         description='یک عطر مردانه قوی و جذاب با ترکیب فلفل، آمبروکسان و لاوندر. بوی بیابان‌های وحشی و آزادی مطلق.',
         image_url='https://images.unsplash.com/photo-1588405748880-12d1d2a59f75?w=600&q=80',
         image_url_2='https://images.unsplash.com/photo-1541643600914-78b084683702?w=600&q=80',
         image_url_3='https://images.unsplash.com/photo-1575351881847-b3bf188d19aa?w=600&q=80',
         gender='men', size_ml=100, rating=4.9, reviews_count=5621,
         top_note='برگاموت، فلفل', heart_note='لاوندر', base_note='آمبروکسان، صندل، سدر',
         is_featured=True, is_bestseller=True, color_hex='#2980B9', category_id=2),

    dict(name="Acqua di Giò Profumo", brand='Giorgio Armani', price=3900000,
         description='یک عطر آبی و تازه با پس‌زمینه‌ای دودی و اسموکی. ترکیبی از bergamot، رزماری و ماده incense برای مردان خاص.',
         image_url='https://images.unsplash.com/photo-1523293182086-7651a899d37f?w=600&q=80',
         image_url_2='https://images.unsplash.com/photo-1557170334-a9632e77c6e4?w=600&q=80',
         image_url_3='https://images.unsplash.com/photo-1586495777744-4e6232bf2f52?w=600&q=80',
         gender='men', size_ml=75, rating=4.7, reviews_count=2134,
         top_note='برگاموت', heart_note='رزماری، ژرانیوم', base_note='بخور، پاچولی، چرم',
         is_featured=True, color_hex='#1ABC9C', category_id=2),

    dict(name='Bleu de Chanel', brand='Chanel', price=4100000, original_price=4600000,
         description='یک عطر چوبی و معطر برای مردانی که می‌دانند چه می‌خواهند. ترکیب لیمو، یاسمن و کدر برای یک اثرگذاری پایدار.',
         image_url='https://images.unsplash.com/photo-1571781926291-c477ebfd024b?w=600&q=80',
         image_url_2='https://images.unsplash.com/photo-1588405748880-12d1d2a59f75?w=600&q=80',
         image_url_3='https://images.unsplash.com/photo-1523293182086-7651a899d37f?w=600&q=80',
         gender='men', size_ml=100, rating=4.8, reviews_count=3456,
         top_note='لیمو، نعناع', heart_note='یاسمن، ژنجیبر', base_note='صندل، سدر، وتیور',
         is_featured=True, is_bestseller=True, color_hex='#34495E', category_id=2),

    dict(name='Paco Rabanne 1 Million', brand='Paco Rabanne', price=3300000,
         description='یک عطر خاص و لوکس برای مردانی که دوست دارند در مرکز توجه باشند. ترکیب گریپ‌فروت، دارچین و چرم.',
         image_url='https://images.unsplash.com/photo-1547887537-6158d64c35b3?w=600&q=80',
         image_url_2='https://images.unsplash.com/photo-1575351881847-b3bf188d19aa?w=600&q=80',
         image_url_3='https://images.unsplash.com/photo-1571781926291-c477ebfd024b?w=600&q=80',
         gender='men', size_ml=50, rating=4.6, reviews_count=1789,
         top_note='گریپ‌فروت', heart_note='دارچین، رز', base_note='چرم، عنبر، چوب'),

    # Unisex
    dict(name='Tom Ford Black Orchid', brand='Tom Ford', price=6500000, original_price=7200000,
         description='یک عطر ثروتمند، تاریک و مرموز. ترکیبی منحصربه‌فرد از ارکیده سیاه، تروفل، زعفران و وانیل که فضای رازآلودی می‌آفریند.',
         image_url='https://images.unsplash.com/photo-1586495777744-4e6232bf2f52?w=600&q=80',
         image_url_2='https://images.unsplash.com/photo-1547887537-6158d64c35b3?w=600&q=80',
         image_url_3='https://images.unsplash.com/photo-1592945403407-9caf930cffdf?w=600&q=80',
         gender='unisex', size_ml=100, rating=4.9, reviews_count=987,
         top_note='تروفل، گاردنیا', heart_note='ارکیده سیاه، لوتوس', base_note='وانیل، وتیور، صندل',
         is_featured=True, is_new=True, color_hex='#1A1A2E', category_id=3),

    dict(name='Jo Malone Peony & Blush Suede', brand='Jo Malone', price=5800000,
         description='یک عطر رمانتیک و لطیف با ترکیب پیونی، سیب قرمز و سوئد. یک تجربه حسی ناب از لندن.',
         image_url='https://images.unsplash.com/photo-1557170334-a9632e77c6e4?w=600&q=80',
         image_url_2='https://images.unsplash.com/photo-1587017539504-67cfbddac569?w=600&q=80',
         image_url_3='https://images.unsplash.com/photo-1541643600914-78b084683702?w=600&q=80',
         gender='unisex', size_ml=100, rating=4.7, reviews_count=543,
         top_note='سیب قرمز', heart_note='پیونی، رز', base_note='سوئد، چوب صندل',
         is_new=True, color_hex='#E8B4B8', category_id=3),

    dict(name='Byredo Gypsy Water', brand='Byredo', price=7200000, original_price=8000000,
         description='الهام گرفته از زندگی کولی‌ها و آزادی. ترکیب برگاموت، فلفل، لیمو، عنبر و صندل برای روح‌های آزاد.',
         image_url='https://images.unsplash.com/photo-1575351881847-b3bf188d19aa?w=600&q=80',
         image_url_2='https://images.unsplash.com/photo-1523293182086-7651a899d37f?w=600&q=80',
         image_url_3='https://images.unsplash.com/photo-1588405748880-12d1d2a59f75?w=600&q=80',
         gender='unisex', size_ml=100, rating=4.8, reviews_count=321,
         top_note='برگاموت، لیمو، فلفل', heart_note='ارزن، جوز هندی', base_note='عنبر، صندل، وانیل',
         is_featured=True, color_hex='#795548', category_id=3),
]


def seed():
    with app.app_context():
        db.drop_all()
        db.create_all()

        # Categories
        cats = [
            Category(name='women', name_fa='زنانه', icon='fas fa-venus'),
            Category(name='men', name_fa='مردانه', icon='fas fa-mars'),
            Category(name='unisex', name_fa='یونیسکس', icon='fas fa-transgender'),
        ]
        for c in cats:
            db.session.add(c)
        db.session.flush()

        cat_map = {c.name: c.id for c in cats}

        for p in PRODUCTS:
            if 'category_id' not in p:
                p['category_id'] = cat_map.get(p.get('gender', 'unisex'), 1)
            prod = Product(**p)
            db.session.add(prod)

        # Admin user
        admin = User(name='مدیر سیستم', email='admin@luxperfume.ir', is_admin=True)
        admin.set_password('admin1234')
        db.session.add(admin)

        # Demo user
        demo = User(name='علی احمدی', email='demo@example.com')
        demo.set_password('demo1234')
        db.session.add(demo)

        db.session.commit()
        print('✅ Database seeded successfully!')
        print('Admin: admin@luxperfume.ir / admin1234')
        print('Demo:  demo@example.com   / demo1234')


if __name__ == '__main__':
    seed()
