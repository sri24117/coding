"""Aggregate all content modules in book order."""
import c00_intro
import c01_python
import c02_web
import c03_django
import c04_fastapi
import c05_db
import c06_auth
import c07_devops
import c08_frontend
import c09_genai
import c10_integrations
import c11_sysdesign
import c12_projects
import c13_resume
import c14_practice
import c15_rapidfire
import c16_behavioral
import c17_revision

BLOCKS = []
for mod in [c00_intro, c01_python, c02_web, c03_django, c04_fastapi, c05_db,
            c06_auth, c07_devops, c08_frontend, c09_genai, c10_integrations,
            c11_sysdesign, c12_projects, c13_resume, c14_practice,
            c15_rapidfire, c16_behavioral, c17_revision]:
    BLOCKS.extend(mod.BLOCKS)
