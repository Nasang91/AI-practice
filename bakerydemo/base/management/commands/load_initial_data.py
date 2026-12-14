import json
import os
import tempfile

from django.apps import apps
from django.conf import settings
from django.core.files.storage import default_storage, FileSystemStorage
from django.core.management.base import BaseCommand
from django.core.management import call_command

from wagtail.models import Locale, Page, Site, TranslatableMixin

# The fixture was dumped with Wagtail 2.16. These models moved in later Wagtail releases.
MOVED_MODELS = {
    'wagtailsearch.query': 'wagtailsearchpromotions.query',  # Wagtail 5.0
    'wagtailsearch.querydailyhits': 'wagtailsearchpromotions.querydailyhits',  # Wagtail 5.0
}


def upgrade_fixture(objects):
    """
    Read the 2.16 fixture as the current Wagtail expects it, without changing its content:
    - moved model labels (search promotions),
    - GroupPagePermission.permission_type -> permission (same mapping as Wagtail's
      migration 0086: "edit" becomes "change_page", the others "<type>_page"),
    - FormSubmission.form_data stored as a JSON string -> JSON value (JSONField),
    - translatable rows without a locale get the default locale. Wagtail 2.16 filled it in
      while loading; since Wagtail 7.3 the default is no longer resolved during fixture load.
    """
    default_locale = Locale.get_default().pk
    for obj in objects:
        obj['model'] = MOVED_MODELS.get(obj['model'], obj['model'])
        fields = obj['fields']
        model = apps.get_model(obj['model'])
        if issubclass(model, TranslatableMixin) and 'locale' not in fields:
            fields['locale'] = default_locale
        if obj['model'] == 'wagtailcore.grouppagepermission' and 'permission_type' in fields:
            permission_type = fields.pop('permission_type')
            if permission_type == 'edit':
                permission_type = 'change'
            fields['permission'] = [f'{permission_type}_page', 'wagtailcore', 'page']
        if obj['model'] == 'wagtailforms.formsubmission' and isinstance(fields.get('form_data'), str):
            fields['form_data'] = json.loads(fields['form_data'])
    return objects


class Command(BaseCommand):
    def _copy_files(self, local_storage, path):
        """
        Recursively copy files from local_storage to default_storage. Used
        to automatically bootstrap the media directory (both locally and on
        cloud providers) with the images linked from the initial data (and
        included in MEDIA_ROOT).
        """
        directories, file_names = local_storage.listdir(path)
        for directory in directories:
            self._copy_files(local_storage, path + directory + '/')
        for file_name in file_names:
            with local_storage.open(path + file_name) as file_:
                default_storage.save(path + file_name, file_)

    def handle(self, **options):
        fixtures_dir = os.path.join(settings.PROJECT_DIR, 'base', 'fixtures')
        fixture_file = os.path.join(fixtures_dir, 'bakerydemo.json')

        print("Copying media files to configured storage...")
        local_storage = FileSystemStorage(os.path.join(fixtures_dir, 'media'))
        self._copy_files(local_storage, '')  # file storage paths are relative

        # Wagtail creates default Site and Page instances during install, but we already have
        # them in the data load. Remove the auto-generated ones.
        if Site.objects.filter(hostname='localhost').exists():
            Site.objects.get(hostname='localhost').delete()
        if Page.objects.filter(title='Welcome to your new Wagtail site!').exists():
            Page.objects.get(title='Welcome to your new Wagtail site!').delete()

        with open(fixture_file, encoding='utf-8') as f:
            objects = upgrade_fixture(json.load(f))
        with tempfile.TemporaryDirectory() as tmp:
            upgraded_file = os.path.join(tmp, 'bakerydemo.json')
            with open(upgraded_file, 'w', encoding='utf-8') as f:
                json.dump(objects, f)
            call_command('loaddata', upgraded_file, verbosity=0)
        call_command('update_index', verbosity=0)

        print("Awesome. Your data is loaded! The bakery's doors are almost ready to open...")
