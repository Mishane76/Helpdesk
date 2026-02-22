from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.tickets.models import Category, Ticket, TicketMessage

User = get_user_model()


class Command(BaseCommand):
    help = 'Initialize database with sample data'

    def handle(self, *args, **options):
        self.stdout.write('Initializing database...')

        # Create test users
        if not User.objects.filter(username='client1').exists():
            client = User.objects.create_user(
                username='client1',
                email='client@example.com',
                password='password123',
                first_name='Jan',
                last_name='Klient',
                role=User.Role.CLIENT
            )
            self.stdout.write(self.style.SUCCESS(f'✓ Created client user: {client.username}'))

        if not User.objects.filter(username='technician1').exists():
            tech = User.objects.create_user(
                username='technician1',
                email='tech@example.com',
                password='password123',
                first_name='Petr',
                last_name='Technik',
                role=User.Role.TECHNICIAN,
                is_staff=True
            )
            self.stdout.write(self.style.SUCCESS(f'✓ Created technician user: {tech.username}'))

        if not User.objects.filter(username='admin1').exists():
            admin = User.objects.create_user(
                username='admin1',
                email='admin@example.com',
                password='admin123',
                first_name='Admin',
                last_name='User',
                role=User.Role.ADMIN,
                is_staff=True,
                is_superuser=True
            )
            self.stdout.write(self.style.SUCCESS(f'✓ Created admin user: {admin.username}'))

        # Create categories
        categories = ['Technická podpora', 'Fakturace', 'Obecné dotazy', 'Feature request']
        for cat_name in categories:
            if not Category.objects.filter(name=cat_name).exists():
                cat = Category.objects.create(
                    name=cat_name,
                    description=f'Kategorie: {cat_name}'
                )
                self.stdout.write(self.style.SUCCESS(f'✓ Created category: {cat.name}'))

        # Create sample tickets
        client = User.objects.get(username='client1')
        tech = User.objects.get(username='technician1')
        tech_cat = Category.objects.get(name='Technická podpora')

        if not Ticket.objects.filter(title='Problém s přihlášením').exists():
            ticket = Ticket.objects.create(
                title='Problém s přihlášením',
                description='Nemohu se přihlásit do systému. Dostávám chybu "Invalid credentials".',
                priority=Ticket.Priority.MEDIUM,
                status=Ticket.Status.ASSIGNED,
                created_by=client,
                assigned_to=tech,
                category=tech_cat
            )
            
            # Add message
            TicketMessage.objects.create(
                ticket=ticket,
                user=tech,
                message='Dobrý den, podívám se na to. Můžete mi prosím poslat screenshot chyby?'
            )
            
            self.stdout.write(self.style.SUCCESS(f'✓ Created sample ticket: {ticket.title}'))

        self.stdout.write(self.style.SUCCESS('✓ Database initialization complete!'))
        self.stdout.write(self.style.SUCCESS('\nTest credentials:'))
        self.stdout.write('  Client: client1 / password123')
        self.stdout.write('  Technician: technician1 / password123')
        self.stdout.write('  Admin: admin1 / admin123')
