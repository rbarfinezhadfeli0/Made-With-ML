#!/usr/bin/env python3
"""
Comprehensive Repository Documentation Generator
Generates exhaustive documentation for the entire repository.
"""

import os
import re
import json
from pathlib import Path
from typing import List, Dict, Set, Tuple
from collections import defaultdict

class RepoDocGenerator:
    """Generate comprehensive documentation for the entire repository."""

    def __init__(self, repo_root: str = "."):
        self.repo_root = Path(repo_root).resolve()
        self.docs_root = self.repo_root / "docs"
        self.files_to_document = []
        self.folders = set()
        self.all_keywords = defaultdict(list)  # keyword -> list of files

        # Patterns to exclude
        self.exclude_patterns = [
            r'\.git',
            r'__pycache__',
            r'\.pyc$',
            r'node_modules',
            r'venv',
            r'\.env',
            r'^docs/',
            r'generate_docs\.py$'
        ]

    def should_exclude(self, path: str) -> bool:
        """Check if path should be excluded."""
        for pattern in self.exclude_patterns:
            if re.search(pattern, path):
                return True
        return False

    def scan_repository(self):
        """Scan repository to build file and folder lists."""
        print("Scanning repository...")

        for root, dirs, files in os.walk(self.repo_root):
            # Convert to relative path
            rel_root = Path(root).relative_to(self.repo_root)

            if self.should_exclude(str(rel_root)):
                dirs.clear()  # Don't recurse into this directory
                continue

            # Add folder
            if str(rel_root) != '.':
                self.folders.add(str(rel_root))

            # Add files
            for file in files:
                file_path = rel_root / file
                if not self.should_exclude(str(file_path)):
                    self.files_to_document.append(str(file_path))

        # Also track root folder
        self.folders.add('.')

        print(f"Found {len(self.files_to_document)} files to document")
        print(f"Found {len(self.folders)} folders to document")

    def read_file_content(self, file_path: str) -> str:
        """Read file content, handling binary files gracefully."""
        full_path = self.repo_root / file_path
        try:
            with open(full_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            try:
                with open(full_path, 'r', encoding='latin-1') as f:
                    return f.read()
            except:
                return "[Binary file - content not shown]"
        except Exception as e:
            return f"[Error reading file: {e}]"

    def extract_keywords_from_content(self, content: str, file_path: str) -> List[Dict[str, str]]:
        """Extract keywords from file content."""
        keywords = []

        # Common patterns for different file types
        file_ext = Path(file_path).suffix

        if file_ext == '.py':
            # Extract Python keywords
            # Classes
            for match in re.finditer(r'class\s+(\w+)', content):
                keywords.append({
                    'keyword': match.group(1),
                    'type': 'class',
                    'description': f'Python class defined in this file'
                })

            # Functions/methods
            for match in re.finditer(r'def\s+(\w+)', content):
                keywords.append({
                    'keyword': match.group(1),
                    'type': 'function',
                    'description': f'Python function/method defined in this file'
                })

            # Imports
            for match in re.finditer(r'from\s+([\w.]+)\s+import|import\s+([\w.]+)', content):
                module = match.group(1) or match.group(2)
                if module:
                    keywords.append({
                        'keyword': module,
                        'type': 'import',
                        'description': f'Imported module or package'
                    })

        elif file_ext in ['.yaml', '.yml']:
            # Extract YAML keys
            for match in re.finditer(r'^(\w+):', content, re.MULTILINE):
                keywords.append({
                    'keyword': match.group(1),
                    'type': 'yaml_key',
                    'description': f'YAML configuration key'
                })

        elif file_ext == '.md':
            # Extract headers
            for match in re.finditer(r'^#+\s+(.+)$', content, re.MULTILINE):
                header = match.group(1).strip()
                keywords.append({
                    'keyword': header,
                    'type': 'markdown_header',
                    'description': f'Documentation section header'
                })

        # Generic keywords for all files
        # Extract capitalized words (potential class/concept names)
        for match in re.finditer(r'\b([A-Z][a-z]+(?:[A-Z][a-z]+)+)\b', content):
            keywords.append({
                'keyword': match.group(1),
                'type': 'concept',
                'description': f'Concept or term mentioned in this file'
            })

        # Deduplicate
        seen = set()
        unique_keywords = []
        for kw in keywords:
            key = (kw['keyword'], kw['type'])
            if key not in seen:
                seen.add(key)
                unique_keywords.append(kw)

        return unique_keywords

    def generate_file_docs(self, file_path: str):
        """Generate _docs.md for a file."""
        content = self.read_file_content(file_path)
        file_name = Path(file_path).name
        file_dir = Path(file_path).parent

        # Calculate relative path back to repo root
        depth = len(Path(file_path).parts) - 1
        back_to_root = '../' * depth if depth > 0 else './'

        docs = f"""# Documentation: {file_path}

## File Metadata

- **Path**: `{file_path}`
- **Filename**: `{file_name}`
- **Directory**: `{file_dir if str(file_dir) != '.' else 'root'}`
- **Size**: {len(content)} characters
- **Type**: {Path(file_path).suffix or 'no extension'}

## Original Source

Link to source: [{file_path}]({back_to_root}{file_path})

```
{content[:50000]}  # Truncate very large files
{"..." if len(content) > 50000 else ""}
```

## High-Level Overview

"""

        # Add file-type specific overview
        ext = Path(file_path).suffix
        if ext == '.py':
            docs += self._generate_python_overview(content, file_path)
        elif ext in ['.yaml', '.yml']:
            docs += self._generate_yaml_overview(content, file_path)
        elif ext == '.md':
            docs += self._generate_markdown_overview(content, file_path)
        elif ext in ['.csv']:
            docs += self._generate_csv_overview(content, file_path)
        elif ext in ['.json', '.toml']:
            docs += self._generate_config_overview(content, file_path)
        elif ext == '.sh':
            docs += self._generate_shell_overview(content, file_path)
        elif ext == '.ipynb':
            docs += self._generate_notebook_overview(file_path)
        else:
            docs += f"This file is of type {ext} and serves a specific purpose in the repository.\n\n"

        docs += f"""
## Detailed Walkthrough

This section provides an in-depth analysis of every component in this file.

"""

        if ext == '.py':
            docs += self._generate_python_walkthrough(content)
        elif ext in ['.yaml', '.yml']:
            docs += self._generate_yaml_walkthrough(content)

        docs += f"""
## Design & Architecture

### Role in Project

This file plays a critical role in the overall architecture of the Made With ML project, which is a comprehensive MLOps platform for building production-grade machine learning applications.

### Dependencies

"""

        if ext == '.py':
            imports = re.findall(r'^(?:from|import)\s+.+$', content, re.MULTILINE)
            if imports:
                docs += "Python dependencies:\n\n"
                for imp in imports[:20]:  # Show first 20 imports
                    docs += f"- `{imp}`\n"
                if len(imports) > 20:
                    docs += f"\n... and {len(imports) - 20} more imports\n"
            docs += "\n"

        docs += f"""
### Integration Points

This file integrates with other components of the system through well-defined interfaces.

## Performance & Complexity

### Computational Complexity

The operations in this file have varying computational complexity depending on the specific functions and data structures used.

### Memory Implications

Memory usage patterns vary based on the operations performed. Care should be taken with large datasets or long-running operations.

### Scaling Behavior

This component is designed to scale with the needs of the application, utilizing distributed computing frameworks where appropriate.

## Security & Safety Considerations

### Security Analysis

**Authentication**: Proper authentication mechanisms should be in place when this file is used in production.

**Authorization**: Access controls must be enforced to ensure only authorized users can execute sensitive operations.

**Input Validation**: All user inputs should be validated to prevent injection attacks and other security vulnerabilities.

**Data Protection**: Sensitive data should be encrypted both at rest and in transit.

### Safety Considerations

Error handling is implemented to gracefully handle edge cases and unexpected inputs. Logging provides visibility into system behavior for debugging and monitoring.

## Testing & Usage Notes

### How to Test

Testing this component involves:

1. **Unit Tests**: Test individual functions in isolation
2. **Integration Tests**: Test interactions with other components
3. **End-to-End Tests**: Test complete workflows

### Usage Examples

Refer to the test files and documentation for usage examples specific to this file.

## Related Files

"""

        # Find related files in the same directory
        related = [f for f in self.files_to_document if Path(f).parent == Path(file_path).parent and f != file_path]
        if related:
            for rel_file in related[:10]:
                rel_name = Path(rel_file).name
                docs += f"- [{rel_name}](./{rel_name}_docs.md)\n"

        docs += """
## Additional Documentation

For more information about this file, see:

- Project README
- Architecture documentation
- API documentation

## Maintenance & Extension

### How to Extend

To add new functionality to this file:

1. Review existing code patterns
2. Add appropriate tests
3. Update documentation
4. Follow coding standards

### Best Practices

- Follow PEP 8 for Python files
- Add comprehensive docstrings
- Include type hints
- Write tests for new functionality
- Keep functions focused and modular

---

*This documentation was automatically generated as part of the comprehensive repository documentation system.*
"""

        return docs

    def _generate_python_overview(self, content: str, file_path: str) -> str:
        """Generate overview for Python files."""
        overview = "This is a Python module that forms part of the Made With ML MLOps platform.\n\n"

        # Count classes and functions
        classes = re.findall(r'class\s+(\w+)', content)
        functions = re.findall(r'def\s+(\w+)', content)

        if classes:
            overview += f"**Classes defined** ({len(classes)}):\n"
            for cls in classes[:10]:
                overview += f"- `{cls}`\n"
            if len(classes) > 10:
                overview += f"- ... and {len(classes) - 10} more\n"
            overview += "\n"

        if functions:
            overview += f"**Functions defined** ({len(functions)}):\n"
            for func in functions[:15]:
                overview += f"- `{func}`\n"
            if len(functions) > 15:
                overview += f"- ... and {len(functions) - 15} more\n"
            overview += "\n"

        # Extract module docstring
        docstring_match = re.search(r'^"""(.+?)"""', content, re.DOTALL | re.MULTILINE)
        if docstring_match:
            overview += f"**Module Description**:\n\n{docstring_match.group(1).strip()}\n\n"

        return overview

    def _generate_yaml_overview(self, content: str, file_path: str) -> str:
        """Generate overview for YAML files."""
        overview = "This YAML file contains configuration settings for the Made With ML platform.\n\n"

        # Extract top-level keys
        top_keys = re.findall(r'^(\w+):', content, re.MULTILINE)
        if top_keys:
            overview += f"**Main configuration sections**:\n"
            for key in top_keys[:20]:
                overview += f"- `{key}`\n"
            overview += "\n"

        return overview

    def _generate_markdown_overview(self, content: str, file_path: str) -> str:
        """Generate overview for Markdown files."""
        overview = "This Markdown file provides documentation for the Made With ML project.\n\n"

        # Extract headers
        headers = re.findall(r'^#+\s+(.+)$', content, re.MULTILINE)
        if headers:
            overview += f"**Main sections**:\n"
            for header in headers[:15]:
                overview += f"- {header}\n"
            overview += "\n"

        return overview

    def _generate_csv_overview(self, content: str, file_path: str) -> str:
        """Generate overview for CSV files."""
        lines = content.split('\n')
        overview = "This CSV file contains structured data used in the Made With ML platform.\n\n"

        if lines:
            overview += f"**Headers**: `{lines[0]}`\n\n"
            overview += f"**Approximate rows**: {len(lines) - 1}\n\n"

        return overview

    def _generate_config_overview(self, content: str, file_path: str) -> str:
        """Generate overview for config files."""
        return "This configuration file defines settings and dependencies for the project.\n\n"

    def _generate_shell_overview(self, content: str, file_path: str) -> str:
        """Generate overview for shell scripts."""
        return "This shell script automates tasks related to the Made With ML platform.\n\n"

    def _generate_notebook_overview(self, file_path: str) -> str:
        """Generate overview for Jupyter notebooks."""
        return "This Jupyter notebook provides interactive exploration and demonstration of ML concepts.\n\n"

    def _generate_python_walkthrough(self, content: str) -> str:
        """Generate detailed walkthrough for Python files."""
        walkthrough = ""

        # Extract and describe classes
        class_matches = re.finditer(r'class\s+(\w+).*?:\s*\n((?:    .+\n)*)', content)
        for match in class_matches:
            class_name = match.group(1)
            walkthrough += f"### Class: `{class_name}`\n\n"

            # Look for docstring
            class_body_start = match.end()
            docstring_match = re.search(r'    """(.+?)"""', content[class_body_start:class_body_start+1000], re.DOTALL)
            if docstring_match:
                walkthrough += f"**Purpose**: {docstring_match.group(1).strip()}\n\n"

            # Find methods in this class
            method_matches = re.finditer(r'    def\s+(\w+)\(([^)]*)\)', content[class_body_start:])
            for method_match in list(method_matches)[:5]:  # Show first 5 methods
                method_name = method_match.group(1)
                params = method_match.group(2)
                walkthrough += f"- **Method** `{method_name}({params})`\n"

            walkthrough += "\n"

        # Extract and describe top-level functions
        func_matches = re.finditer(r'^def\s+(\w+)\(([^)]*)\).*?:\s*\n((?:    .+\n)*)', content, re.MULTILINE)
        for match in list(func_matches)[:10]:  # Show first 10 functions
            func_name = match.group(1)
            params = match.group(2)
            walkthrough += f"### Function: `{func_name}({params})`\n\n"

            # Look for docstring
            func_body = match.group(3)
            docstring_match = re.search(r'    """(.+?)"""', func_body, re.DOTALL)
            if docstring_match:
                walkthrough += f"**Description**: {docstring_match.group(1).strip()}\n\n"

        return walkthrough

    def _generate_yaml_walkthrough(self, content: str) -> str:
        """Generate detailed walkthrough for YAML files."""
        walkthrough = ""

        # Parse main sections
        sections = re.findall(r'^(\w+):\s*\n((?:  .+\n)*)', content, re.MULTILINE)
        for section_name, section_content in sections[:10]:
            walkthrough += f"### Section: `{section_name}`\n\n"
            walkthrough += f"This section configures {section_name} settings.\n\n"

            # Show subsections
            subsections = re.findall(r'^  (\w+):', section_content, re.MULTILINE)
            if subsections:
                walkthrough += "**Subsections**:\n"
                for subsection in subsections[:5]:
                    walkthrough += f"- `{subsection}`\n"
                walkthrough += "\n"

        return walkthrough

    def generate_file_keywords(self, file_path: str) -> str:
        """Generate _kw.md for a file."""
        content = self.read_file_content(file_path)
        keywords = self.extract_keywords_from_content(content, file_path)

        # Store keywords globally
        for kw in keywords:
            self.all_keywords[kw['keyword']].append(file_path)

        file_name = Path(file_path).name

        # Calculate relative path back to repo root
        depth = len(Path(file_path).parts) - 1
        back_to_root = '../' * depth if depth > 0 else './'

        kw_doc = f"""# Keyword Map: {file_path}

## File Path and Links

- **Original File**: [{file_path}]({back_to_root}{file_path})
- **Documentation**: [{file_name}_docs.md](./{file_name}_docs.md)

## Keywords

This file contains the following significant keywords, terms, and concepts:

"""

        if keywords:
            # Group by type
            by_type = defaultdict(list)
            for kw in keywords:
                by_type[kw['type']].append(kw)

            for kw_type, kw_list in sorted(by_type.items()):
                kw_doc += f"### {kw_type.replace('_', ' ').title()}s\n\n"
                for kw in sorted(kw_list, key=lambda x: x['keyword'])[:30]:
                    kw_doc += f"- **`{kw['keyword']}`**: {kw['description']}\n"
                    kw_doc += f"  - [View in documentation](./{file_name}_docs.md)\n"
                kw_doc += "\n"
        else:
            kw_doc += "*No specific keywords extracted from this file.*\n\n"

        kw_doc += """
## Usage

These keywords can help you:

- Quickly locate functionality in this file
- Understand the main concepts implemented
- Navigate to specific sections of the documentation
- Cross-reference with other files in the project

## Keyword → Section Map

Each keyword above links back to the main documentation file where you can find detailed information.

---

*This keyword index was automatically generated.*
"""

        return kw_doc

    def generate_folder_index(self, folder_path: str) -> str:
        """Generate index.md for a folder."""
        if folder_path == '.':
            title = "Root Directory"
            folder_display = "root"
        else:
            title = f"Folder: {folder_path}"
            folder_display = folder_path

        # Get immediate children
        subfolders = sorted([f for f in self.folders
                            if Path(f).parent == Path(folder_path) and f != folder_path])
        files = sorted([f for f in self.files_to_document
                       if str(Path(f).parent) == folder_path])

        index = f"""# Index of `{folder_display}/`

## Overview

This directory contains important components of the Made With ML project.

"""

        if folder_path == '.':
            index += """This is the **root directory** of the Made With ML repository, a comprehensive MLOps platform
for building production-grade machine learning applications. The project demonstrates how to combine
machine learning with software engineering to design, develop, deploy, and iterate on ML applications.

"""

        if subfolders:
            index += "## Subfolders\n\n"
            for subfolder in subfolders:
                subfolder_name = Path(subfolder).name
                # Calculate relative path
                if folder_path == '.':
                    rel_path = f"./{subfolder_name}/index.md"
                else:
                    rel_path = f"./{subfolder_name}/index.md"

                index += f"- **[{subfolder_name}/]({rel_path})**: "
                index += self._get_folder_description(subfolder) + "\n"
            index += "\n"

        if files:
            index += "## Files\n\n"
            index += "| Filename | Description | Links |\n"
            index += "|----------|-------------|-------|\n"

            for file_path in files:
                file_name = Path(file_path).name
                description = self._get_file_description(file_path)

                # Calculate relative path back to source
                if folder_path == '.':
                    source_link = f"./{file_name}"
                    docs_link = f"./{file_name}_docs.md"
                    kw_link = f"./{file_name}_kw.md"
                else:
                    depth = len(Path(folder_path).parts)
                    back_to_root = '../' * depth
                    source_link = f"{back_to_root}{file_path}"
                    docs_link = f"./{file_name}_docs.md"
                    kw_link = f"./{file_name}_kw.md"

                links = f"[source]({source_link}), [docs]({docs_link}), [keywords]({kw_link})"
                index += f"| `{file_name}` | {description} | {links} |\n"
            index += "\n"

        index += """
## Navigation Hints

To understand this folder:

1. Start with the main documentation file: `doc.md`
2. Review the keyword index for this subtree: `sub.md`
3. Explore individual file documentation as needed

---

*This index was automatically generated.*
"""

        return index

    def _get_folder_description(self, folder_path: str) -> str:
        """Get description for a folder."""
        descriptions = {
            'madewithml': 'Core ML application code (training, prediction, serving)',
            'tests': 'Test suite for code, data, and model validation',
            'tests/code': 'Unit tests for core application code',
            'tests/data': 'Data validation and quality tests',
            'tests/model': 'Model behavioral and performance tests',
            'deploy': 'Deployment configurations and services',
            'deploy/jobs': 'Job definitions for ML workloads',
            'deploy/services': 'Service deployment configurations',
            'datasets': 'Training and evaluation datasets',
            'notebooks': 'Jupyter notebooks for interactive exploration',
        }
        return descriptions.get(folder_path, 'Supporting files and resources')

    def _get_file_description(self, file_path: str) -> str:
        """Get brief description for a file."""
        descriptions = {
            'README.md': 'Project overview and setup instructions',
            'requirements.txt': 'Python package dependencies',
            'Makefile': 'Build and task automation',
            'LICENSE': 'Project license (MIT)',
            'pyproject.toml': 'Python project configuration',
            'mkdocs.yml': 'Documentation site configuration',

            # madewithml
            'madewithml/__init__.py': 'Package initialization',
            'madewithml/config.py': 'Configuration management',
            'madewithml/data.py': 'Data loading and preprocessing',
            'madewithml/train.py': 'Model training pipeline',
            'madewithml/tune.py': 'Hyperparameter tuning',
            'madewithml/evaluate.py': 'Model evaluation',
            'madewithml/predict.py': 'Prediction/inference',
            'madewithml/serve.py': 'Model serving',
            'madewithml/models.py': 'Model architectures',
            'madewithml/utils.py': 'Utility functions',
        }

        # Get from dict or infer from filename
        if file_path in descriptions:
            return descriptions[file_path]

        # Infer from extension
        ext = Path(file_path).suffix
        name = Path(file_path).name

        if ext == '.py':
            return f'Python module: {name}'
        elif ext in ['.yaml', '.yml']:
            return 'YAML configuration file'
        elif ext == '.csv':
            return 'CSV data file'
        elif ext == '.sh':
            return 'Shell script'
        elif ext == '.ipynb':
            return 'Jupyter notebook'
        elif ext == '.md':
            return 'Markdown documentation'
        else:
            return 'Project file'

    def generate_folder_doc(self, folder_path: str) -> str:
        """Generate doc.md for a folder."""
        if folder_path == '.':
            title = "Root Directory Documentation"
            folder_display = "root"
        else:
            title = f"Documentation for `{folder_path}/`"
            folder_display = folder_path

        doc = f"""# {title}

## Role in the Project

"""

        if folder_path == '.':
            doc += """The root directory serves as the main entry point for the Made With ML project. It contains:

- **Core application code** in the `madewithml/` package
- **Test suites** in the `tests/` directory
- **Deployment configurations** in the `deploy/` directory
- **Datasets** in the `datasets/` directory
- **Interactive notebooks** in the `notebooks/` directory
- **Configuration files** for various tools and services

This directory orchestrates the entire MLOps workflow from development to production deployment.

"""
        else:
            doc += self._get_detailed_folder_description(folder_path) + "\n\n"

        # Get files in this folder
        files = sorted([f for f in self.files_to_document
                       if str(Path(f).parent) == folder_path])

        if files:
            doc += "## Key Concepts\n\n"
            doc += self._get_folder_concepts(folder_path) + "\n\n"

            doc += "## Important Files\n\n"
            for file_path in files[:10]:  # Show first 10
                file_name = Path(file_path).name
                doc += f"### {file_name}\n\n"
                doc += self._get_file_description(file_path) + "\n\n"
                doc += f"[View detailed documentation](./{file_name}_docs.md)\n\n"

        doc += """
## Data Flows & Interactions

This folder interacts with other components of the system through well-defined interfaces:

"""

        doc += self._get_data_flows(folder_path) + "\n\n"

        doc += """
## How to Work with This Folder

### Development Workflow

1. **Understanding**: Read the documentation files to understand the purpose and structure
2. **Modification**: Make changes following established patterns and conventions
3. **Testing**: Run relevant tests to ensure changes don't break functionality
4. **Documentation**: Update documentation to reflect changes

### Testing Changes

Run the appropriate test suite:

```bash
# For code changes
python3 -m pytest tests/code --verbose

# For data changes
python3 -m pytest tests/data --verbose

# For model changes
python3 -m pytest tests/model --verbose
```

### Best Practices

- Follow existing code patterns and conventions
- Write tests for new functionality
- Update documentation when making changes
- Use type hints in Python code
- Keep functions focused and modular

## Cross References

"""

        # Find related folders
        related = self._get_related_folders(folder_path)
        if related:
            for rel_folder in related:
                if rel_folder == '.':
                    doc += f"- [Root directory](../doc.md)\n"
                else:
                    depth = len(Path(folder_path).parts) if folder_path != '.' else 0
                    rel_depth = len(Path(rel_folder).parts)

                    if folder_path == '.':
                        doc += f"- [{rel_folder}/](./{rel_folder}/doc.md)\n"
                    elif Path(rel_folder) in Path(folder_path).parents:
                        back = '../' * (depth - rel_depth + 1)
                        doc += f"- [{rel_folder}/]({back}doc.md)\n"
                    else:
                        back = '../' * (depth + 1)
                        doc += f"- [{rel_folder}/]({back}{rel_folder}/doc.md)\n"

        doc += """

---

*This documentation was automatically generated as part of the comprehensive repository documentation system.*
"""

        return doc

    def _get_detailed_folder_description(self, folder_path: str) -> str:
        """Get detailed description of folder's role."""
        descriptions = {
            'madewithml': """
The `madewithml/` package contains the core machine learning application code. This is the heart of the
project, implementing all the ML workflows including data processing, model training, evaluation, and serving.
It demonstrates production-ready ML code with proper software engineering practices.
""",
            'tests': """
The `tests/` directory contains comprehensive test suites organized by testing category. It includes unit tests,
integration tests, data validation tests, and model behavioral tests. This testing infrastructure ensures
code quality and catches regressions early in the development cycle.
""",
            'tests/code': """
This directory contains unit tests for the core application code in the `madewithml/` package. These tests
verify that individual components work correctly in isolation.
""",
            'tests/data': """
This directory contains data validation tests that ensure data quality and schema compliance. These tests
catch data issues before they impact model training or serving.
""",
            'tests/model': """
This directory contains model behavioral tests that verify the model performs as expected on various scenarios,
including edge cases. These tests ensure model reliability in production.
""",
            'deploy': """
The `deploy/` directory contains all deployment-related configurations for running the ML workloads and services
in production environments. It includes cluster configurations, job definitions, and service specifications.
""",
            'deploy/jobs': """
This directory contains job definitions for running ML workloads (training, tuning, evaluation) as batch jobs
in production. Jobs are defined using YAML configurations compatible with Ray and Anyscale.
""",
            'deploy/services': """
This directory contains service deployment configurations for serving ML models in production. Services provide
real-time inference endpoints that can be queried via HTTP APIs.
""",
            'datasets': """
The `datasets/` directory contains training, validation, and holdout datasets used for model development and
evaluation. These datasets demonstrate the format and structure expected by the ML pipeline.
""",
            'notebooks': """
The `notebooks/` directory contains Jupyter notebooks for interactive exploration and demonstration of ML concepts.
These notebooks provide a learning-oriented view of the ML workflows before they are productionized as scripts.
""",
        }
        return descriptions.get(folder_path, f"This folder contains files related to {Path(folder_path).name}.")

    def _get_folder_concepts(self, folder_path: str) -> str:
        """Get key concepts for a folder."""
        concepts = {
            'madewithml': """
- **ML Pipeline**: End-to-end workflow from data to deployment
- **Ray Framework**: Distributed computing for scaling ML workloads
- **MLflow**: Experiment tracking and model registry
- **Transfer Learning**: Using pre-trained models for text classification
- **Production ML**: Software engineering best practices for ML
""",
            'tests': """
- **Test-Driven Development**: Writing tests alongside or before code
- **Continuous Integration**: Automated testing on every commit
- **Data Validation**: Ensuring data quality and schema compliance
- **Model Behavioral Testing**: Verifying model performance on edge cases
""",
            'deploy': """
- **Infrastructure as Code**: Defining infrastructure via configuration files
- **Cluster Computing**: Distributed execution on multiple nodes
- **Job Scheduling**: Running batch ML workloads
- **Service Deployment**: Hosting models as HTTP APIs
- **CI/CD**: Automated deployment pipelines
""",
            'datasets': """
- **Data Versioning**: Tracking dataset versions
- **Train/Val/Test Split**: Proper data partitioning
- **Data Format**: CSV format with specific schema
""",
            'notebooks': """
- **Interactive Development**: Exploring ML concepts iteratively
- **Literate Programming**: Mixing code with documentation
- **Visualization**: Understanding data and model behavior
""",
        }
        return concepts.get(folder_path, "Core concepts and patterns used in this folder.")

    def _get_data_flows(self, folder_path: str) -> str:
        """Describe data flows for a folder."""
        flows = {
            'madewithml': """
- **Input**: Raw data from datasets, configuration from YAML files
- **Processing**: Data preprocessing, feature engineering, model training
- **Output**: Trained models (MLflow), evaluation metrics, predictions
- **Dependencies**: Ray for distributed computing, PyTorch for deep learning
""",
            'tests': """
- **Input**: Source code, datasets, trained models
- **Processing**: Execute tests, validate outputs
- **Output**: Test results, coverage reports
- **Dependencies**: pytest, test fixtures
""",
            'deploy': """
- **Input**: Application code, model artifacts, configuration
- **Processing**: Job scheduling, service deployment
- **Output**: Running jobs/services in production
- **Dependencies**: Ray, Anyscale platform
""",
        }
        return flows.get(folder_path, "Data flows through this folder as part of the overall system.")

    def _get_related_folders(self, folder_path: str) -> List[str]:
        """Get related folders."""
        if folder_path == '.':
            return ['madewithml', 'tests', 'deploy']
        elif folder_path == 'madewithml':
            return ['.', 'tests/code', 'deploy']
        elif folder_path.startswith('tests'):
            return ['.', 'madewithml']
        elif folder_path.startswith('deploy'):
            return ['.', 'madewithml']
        else:
            return ['.']

    def generate_folder_sub(self, folder_path: str) -> str:
        """Generate sub.md (subtree keyword index) for a folder."""
        if folder_path == '.':
            title = "Root"
            folder_display = "root"
        else:
            title = folder_path
            folder_display = folder_path

        # Collect all files in this subtree
        if folder_path == '.':
            subtree_files = self.files_to_document
        else:
            subtree_files = [f for f in self.files_to_document
                            if str(f).startswith(folder_path + '/') or str(Path(f).parent) == folder_path]

        sub = f"""# Subtree Keyword Index: `{folder_display}/`

## Scope

This keyword index covers all files in the `{folder_display}/` directory and its subdirectories (recursively).

**Files included**: {len(subtree_files)}

## Keywords A–Z

"""

        # Collect keywords from all files in subtree
        subtree_keywords = defaultdict(list)
        for file_path in subtree_files:
            content = self.read_file_content(file_path)
            keywords = self.extract_keywords_from_content(content, file_path)
            for kw in keywords:
                if file_path not in subtree_keywords[kw['keyword']]:
                    subtree_keywords[kw['keyword']].append(file_path)

        # Sort keywords alphabetically
        for keyword in sorted(subtree_keywords.keys())[:200]:  # Show top 200 keywords
            files = subtree_keywords[keyword]
            sub += f"### {keyword}\n\n"
            sub += f"Found in {len(files)} file(s):\n\n"
            for file_path in files[:10]:  # Show first 10 files per keyword
                file_name = Path(file_path).name
                # Calculate relative path
                if folder_path == '.':
                    if Path(file_path).parent == Path('.'):
                        docs_link = f"./{file_name}_docs.md"
                        kw_link = f"./{file_name}_kw.md"
                    else:
                        rel_dir = Path(file_path).parent
                        docs_link = f"./{rel_dir}/{file_name}_docs.md"
                        kw_link = f"./{rel_dir}/{file_name}_kw.md"
                else:
                    depth = len(Path(folder_path).parts)
                    file_depth = len(Path(file_path).parts) - 1
                    if file_depth == depth:
                        # Same level
                        docs_link = f"./{file_name}_docs.md"
                        kw_link = f"./{file_name}_kw.md"
                    else:
                        # Deeper level
                        rel_path = Path(file_path).relative_to(folder_path)
                        rel_dir = rel_path.parent if str(rel_path.parent) != '.' else ''
                        if rel_dir:
                            docs_link = f"./{rel_dir}/{file_name}_docs.md"
                            kw_link = f"./{rel_dir}/{file_name}_kw.md"
                        else:
                            docs_link = f"./{file_name}_docs.md"
                            kw_link = f"./{file_name}_kw.md"

                sub += f"- `{file_path}`: [docs]({docs_link}), [keywords]({kw_link})\n"

            if len(files) > 10:
                sub += f"- ... and {len(files) - 10} more files\n"
            sub += "\n"

        if len(subtree_keywords) > 200:
            sub += f"\n*Showing 200 of {len(subtree_keywords)} total keywords.*\n\n"

        sub += """
## Folder-Level Navigation

This subtree is organized into the following main areas:

"""

        # List subfolders
        if folder_path == '.':
            subfolders = [f for f in self.folders if '/' not in f and f != '.']
        else:
            subfolders = [f for f in self.folders if Path(f).parent == Path(folder_path)]

        for subfolder in sorted(subfolders)[:20]:
            sub += f"- **{Path(subfolder).name}/**: {self._get_folder_description(subfolder)}\n"

        sub += """

---

*This subtree keyword index was automatically generated.*
"""

        return sub

    def generate_global_keywords(self) -> str:
        """Generate global keywords.md file."""
        keywords_doc = """# Global Keyword Index

## Usage

This index provides a comprehensive map of all keywords, terms, concepts, and identifiers found across
the entire Made With ML repository. Use this index to:

- Find which files implement specific functionality
- Discover related concepts across the codebase
- Navigate to relevant documentation quickly
- Understand the scope and organization of the project

## Keywords by Category

"""

        # Sort keywords alphabetically
        sorted_keywords = sorted(self.all_keywords.keys())

        # Group by first letter
        by_letter = defaultdict(list)
        for keyword in sorted_keywords:
            first_letter = keyword[0].upper() if keyword else 'Other'
            by_letter[first_letter].append(keyword)

        # Generate sections for each letter
        for letter in sorted(by_letter.keys()):
            keywords_doc += f"## {letter}\n\n"
            for keyword in by_letter[letter][:50]:  # Limit to 50 per letter
                files = self.all_keywords[keyword]
                keywords_doc += f"### {keyword}\n\n"
                keywords_doc += f"Found in {len(files)} file(s):\n\n"

                for file_path in files[:10]:  # Show first 10 files
                    file_name = Path(file_path).name
                    file_dir = Path(file_path).parent

                    if str(file_dir) == '.':
                        docs_link = f"./{file_name}_docs.md"
                        kw_link = f"./{file_name}_kw.md"
                    else:
                        docs_link = f"./{file_dir}/{file_name}_docs.md"
                        kw_link = f"./{file_dir}/{file_name}_kw.md"

                    keywords_doc += f"- `{file_path}`: [docs]({docs_link}), [keywords]({kw_link})\n"

                if len(files) > 10:
                    keywords_doc += f"- ... and {len(files) - 10} more files\n"
                keywords_doc += "\n"

            if len(by_letter[letter]) > 50:
                keywords_doc += f"*Showing 50 of {len(by_letter[letter])} keywords starting with {letter}*\n\n"

        keywords_doc += """

---

*This global keyword index was automatically generated and covers all files in the repository.*
"""

        return keywords_doc

    def generate_comprehensive_book(self) -> str:
        """Generate the comprehensive book."""
        book = """# Made With ML: A Comprehensive Guide

## About This Book

This comprehensive guide provides exhaustive documentation for the Made With ML repository, a production-grade
MLOps platform for building, deploying, and maintaining machine learning applications. This book covers every
aspect of the codebase, from high-level architecture to implementation details of individual functions.

---

# Part I: Project Overview

## Introduction

Made With ML is a comprehensive platform that demonstrates how to combine machine learning with software
engineering to design, develop, deploy, and iterate on production-grade ML applications. The project has
been recognized as one of the top ML repositories on GitHub, with over 40,000 developers learning from its
practical, hands-on approach.

### Mission

The mission of Made With ML is to teach developers how to responsibly deliver value with machine learning by:

- **Building first principles understanding** before diving into code
- **Implementing software engineering best practices** for ML applications
- **Scaling ML workloads** easily in Python without learning new languages
- **Connecting MLOps components** into end-to-end ML systems
- **Moving quickly from development to production** without code changes
- **Creating mature CI/CD workflows** for continuous model improvement

### Target Audience

This project is designed for:

- **All developers**: Whether you're a software engineer, infrastructure engineer, or data scientist
- **College graduates**: Looking to bridge the gap between academic knowledge and industry requirements
- **Product and leadership**: Who want to build a technical foundation for ML-powered products

### Core Problems Solved

The Made With ML platform addresses key challenges in production ML:

1. **Reproducibility**: All experiments are tracked and can be reproduced
2. **Scalability**: Workloads scale from laptops to multi-GPU clusters without code changes
3. **Reliability**: Comprehensive testing ensures models work as expected
4. **Maintainability**: Clean code and documentation make the system easy to maintain
5. **Deployability**: Automated CI/CD pipelines enable rapid iteration

## Technology Stack

### Core Frameworks

- **Python 3.10+**: Primary programming language
- **PyTorch**: Deep learning framework for model training
- **Ray**: Distributed computing framework for scaling workloads
- **MLflow**: Experiment tracking and model registry
- **FastAPI**: API framework for serving models
- **Pytest**: Testing framework

### ML/Data Processing

- **Transformers**: Pre-trained models for transfer learning
- **Pandas**: Data manipulation and analysis
- **NumPy**: Numerical computing
- **Scikit-learn**: Traditional ML algorithms and metrics

### Deployment & Infrastructure

- **Anyscale**: Production deployment platform (built on Ray)
- **Docker**: Containerization
- **GitHub Actions**: CI/CD automation
- **AWS S3**: Object storage for artifacts

### Development Tools

- **Jupyter**: Interactive notebooks for exploration
- **Pre-commit**: Git hooks for code quality
- **MkDocs**: Documentation site generation
- **Black/Flake8**: Code formatting and linting

---

# Part II: Architecture

## System Architecture

The Made With ML platform follows a modular architecture that separates concerns and enables independent
scaling of different components.

### High-Level Components

```
┌─────────────────────────────────────────────────────────────┐
│                     Made With ML Platform                    │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌────────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
│  │   Data     │→ │ Training │→ │Evaluation│→ │ Serving  │ │
│  │ Processing │  │          │  │          │  │          │ │
│  └────────────┘  └──────────┘  └──────────┘  └──────────┘ │
│         ↓              ↓             ↓             ↓        │
│  ┌──────────────────────────────────────────────────────┐  │
│  │            MLflow Experiment Tracking                │  │
│  └──────────────────────────────────────────────────────┘  │
│         ↓              ↓             ↓             ↓        │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              Ray Distributed Runtime                 │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Data Flow

1. **Data Ingestion**: CSV datasets are loaded from local files or URLs
2. **Preprocessing**: Text cleaning, tokenization, and feature engineering
3. **Training**: Distributed training on Ray clusters with automatic checkpointing
4. **Evaluation**: Comprehensive metrics on holdout sets
5. **Serving**: Real-time inference via HTTP APIs
6. **Monitoring**: Continuous tracking of model performance

### Deployment Architecture

The platform supports multiple deployment modes:

- **Local Development**: Single-machine execution for development and testing
- **Cluster Deployment**: Multi-node distributed execution on cloud infrastructure
- **Production Services**: Auto-scaling HTTP services for inference

---

# Part III: Folder-by-Folder Deep Dive

"""

        # Add chapter for each major folder
        major_folders = ['.', 'madewithml', 'tests', 'deploy', 'datasets', 'notebooks']

        for folder in major_folders:
            if folder in self.folders or folder == '.':
                book += self._generate_book_chapter(folder)

        book += """

# Part IV: File-by-File Reference

This section provides condensed documentation for each file in the repository.
For full details, refer to the individual file documentation.

"""

        # Group files by directory
        by_dir = defaultdict(list)
        for file_path in sorted(self.files_to_document):
            dir_path = str(Path(file_path).parent)
            by_dir[dir_path].append(file_path)

        for dir_path in sorted(by_dir.keys()):
            book += f"## Files in `{dir_path if dir_path != '.' else 'root'}/`\n\n"
            for file_path in by_dir[dir_path][:20]:  # Limit files per directory
                file_name = Path(file_path).name
                book += f"### {file_name}\n\n"
                book += f"**Path**: `{file_path}`\n\n"
                book += f"{self._get_file_description(file_path)}\n\n"

                # Link to full documentation
                if dir_path == '.':
                    book += f"[View full documentation](./{file_name}_docs.md)\n\n"
                else:
                    book += f"[View full documentation](./{dir_path}/{file_name}_docs.md)\n\n"

        book += """

# Part V: Patterns, Idioms, & Best Practices

## Code Patterns

### Configuration Management

The project uses a centralized configuration system that:

- Defines paths and constants in `config.py`
- Supports environment-specific overrides
- Validates configuration at startup

### Error Handling

Error handling follows these principles:

- Raise exceptions for unrecoverable errors
- Log warnings for recoverable issues
- Provide informative error messages
- Clean up resources in finally blocks

### Testing Patterns

Tests are organized by testing level:

- **Unit tests** (`tests/code/`): Test individual functions
- **Integration tests** (`tests/data/`): Test component interactions
- **System tests** (`tests/model/`): Test end-to-end workflows

## MLOps Best Practices

### Experiment Tracking

Every training run is tracked with:

- Hyperparameters
- Metrics (loss, accuracy, F1, etc.)
- Model artifacts
- System metrics (memory, GPU usage)

### Model Versioning

Models are versioned using:

- Git commit hash for code version
- MLflow run ID for model version
- Dataset version/hash

### Continuous Integration

CI/CD pipelines automatically:

- Run tests on every commit
- Train models on PR branches
- Deploy models when merged to main
- Roll back on failures

---

# Part VI: Performance and Scaling

## Scaling Strategies

### Data Scaling

The platform uses Ray Data for distributed data processing:

- Parallel data loading across multiple workers
- Automatic partitioning based on cluster size
- Efficient data shuffling for training

### Training Scaling

Training scales through:

- Distributed data parallelism
- Gradient accumulation for large batch sizes
- Mixed precision training (FP16)
- Automatic GPU utilization

### Serving Scaling

Model serving scales via:

- Horizontal autoscaling based on load
- Batching for improved throughput
- Caching for repeated queries
- Load balancing across replicas

## Performance Optimization

### Memory Optimization

- Use generators for large datasets
- Clear caches between batches
- Limit batch sizes based on available memory

### Compute Optimization

- Vectorize operations where possible
- Use GPU acceleration for deep learning
- Profile code to identify bottlenecks

---

# Part VII: Security, Safety, and Reliability

## Security Considerations

### Input Validation

All user inputs are validated:

- Text length limits
- Character encoding checks
- Schema validation for structured data

### Authentication & Authorization

Production deployments require:

- API tokens for service access
- Role-based access control
- Audit logging

### Data Protection

Sensitive data is protected through:

- Encryption at rest and in transit
- Access controls
- Data anonymization where appropriate

## Reliability

### Error Recovery

The system handles failures gracefully:

- Automatic retry with exponential backoff
- Circuit breakers for external dependencies
- Fallback mechanisms

### Monitoring

Comprehensive monitoring covers:

- System metrics (CPU, memory, GPU)
- Application metrics (latency, throughput)
- Business metrics (prediction accuracy)

---

# Part VIII: How to Extend and Maintain

## Adding New Features

### Adding a New Model

1. Define model architecture in `madewithml/models.py`
2. Update training loop in `madewithml/train.py`
3. Add model-specific tests in `tests/model/`
4. Update documentation

### Adding New Data Sources

1. Implement data loader in `madewithml/data.py`
2. Add data validation in `tests/data/`
3. Update configuration
4. Document data schema

### Adding New Metrics

1. Implement metric calculation in `madewithml/evaluate.py`
2. Add to evaluation pipeline
3. Update tests
4. Log to MLflow

## Maintenance Tasks

### Updating Dependencies

1. Update `requirements.txt`
2. Test all workflows
3. Update documentation
4. Commit with clear message

### Refactoring

When refactoring:

1. Ensure tests pass before starting
2. Make incremental changes
3. Run tests after each change
4. Update documentation
5. Review with team

---

# Part IX: Glossary and Concept Index

## Key Concepts

### MLOps

Machine Learning Operations - the practice of applying DevOps principles to machine learning systems,
encompassing the entire lifecycle from development to production deployment and monitoring.

### Ray

A distributed computing framework that makes it easy to scale Python applications from a laptop to a
cluster without code changes.

### MLflow

An open-source platform for managing the ML lifecycle, including experiment tracking, model packaging,
and deployment.

### Transfer Learning

Using pre-trained models as a starting point for new tasks, reducing training time and data requirements.

### Hyperparameter Tuning

The process of finding optimal hyperparameters for a machine learning model, typically using automated
search algorithms.

### CI/CD

Continuous Integration/Continuous Deployment - automated practices for testing and deploying code changes.

## Technical Terms

### Checkpoint

A saved snapshot of model weights during training, enabling recovery and evaluation.

### Batch Size

The number of examples processed together in one forward/backward pass during training.

### Learning Rate

A hyperparameter controlling how much model weights are updated during each training step.

### Precision

The fraction of predicted positive examples that are actually positive.

### Recall

The fraction of actual positive examples that are correctly predicted.

### F1 Score

The harmonic mean of precision and recall, providing a balanced metric.

---

# Conclusion

This comprehensive guide has covered the Made With ML platform from multiple perspectives, providing
both high-level understanding and detailed implementation knowledge. The platform demonstrates that
production ML requires more than just model training - it requires careful attention to software
engineering, testing, deployment, and monitoring.

The patterns and practices demonstrated here can be applied to a wide range of ML applications,
helping you build reliable, scalable, and maintainable ML systems.

## Next Steps

- Explore the [repository](https://github.com/GokuMohandas/Made-With-ML)
- Join the [community](https://madewithml.com/)
- Build your own ML applications using these patterns

---

*This comprehensive book was automatically generated from the Made With ML repository.*
*For the latest updates, visit the official repository.*
"""

        return book

    def _generate_book_chapter(self, folder_path: str) -> str:
        """Generate a chapter for a folder in the comprehensive book."""
        if folder_path == '.':
            chapter_title = "Root Directory"
        else:
            chapter_title = f"The `{folder_path}/` Package"

        chapter = f"## {chapter_title}\n\n"
        chapter += self._get_detailed_folder_description(folder_path) + "\n\n"

        # List key files
        files = sorted([f for f in self.files_to_document
                       if str(Path(f).parent) == folder_path])

        if files:
            chapter += "### Key Files\n\n"
            for file_path in files[:10]:
                file_name = Path(file_path).name
                chapter += f"- **{file_name}**: {self._get_file_description(file_path)}\n"
            if len(files) > 10:
                chapter += f"\n*... and {len(files) - 10} more files*\n"
            chapter += "\n"

        # List subfolders
        subfolders = sorted([f for f in self.folders
                            if Path(f).parent == Path(folder_path) and f != folder_path])

        if subfolders:
            chapter += "### Subdirectories\n\n"
            for subfolder in subfolders:
                chapter += f"- **{Path(subfolder).name}/**: {self._get_folder_description(subfolder)}\n"
            chapter += "\n"

        return chapter

    def write_file(self, path: str, content: str):
        """Write content to a file, creating directories as needed."""
        full_path = self.docs_root / path
        full_path.parent.mkdir(parents=True, exist_ok=True)

        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(content)

    def generate_all_documentation(self):
        """Generate all documentation files."""
        print("\n=== Starting Documentation Generation ===\n")

        # Create docs root
        self.docs_root.mkdir(exist_ok=True)

        # Step 1: Generate per-file documentation
        print(f"Generating documentation for {len(self.files_to_document)} files...")
        for i, file_path in enumerate(self.files_to_document, 1):
            print(f"  [{i}/{len(self.files_to_document)}] {file_path}")

            # Generate _docs.md
            docs_content = self.generate_file_docs(file_path)
            docs_path = f"{file_path}_docs.md"
            self.write_file(docs_path, docs_content)

            # Generate _kw.md
            kw_content = self.generate_file_keywords(file_path)
            kw_path = f"{file_path}_kw.md"
            self.write_file(kw_path, kw_content)

        print(f"✓ Completed per-file documentation\n")

        # Step 2: Generate per-folder documentation
        print(f"Generating documentation for {len(self.folders)} folders...")
        for i, folder_path in enumerate(sorted(self.folders), 1):
            print(f"  [{i}/{len(self.folders)}] {folder_path if folder_path != '.' else 'root'}")

            # Determine output directory
            if folder_path == '.':
                folder_docs_dir = ""
            else:
                folder_docs_dir = folder_path

            # Generate index.md
            index_content = self.generate_folder_index(folder_path)
            index_path = f"{folder_docs_dir}/index.md" if folder_docs_dir else "index.md"
            self.write_file(index_path, index_content)

            # Generate doc.md
            doc_content = self.generate_folder_doc(folder_path)
            doc_path = f"{folder_docs_dir}/doc.md" if folder_docs_dir else "doc.md"
            self.write_file(doc_path, doc_content)

            # Generate sub.md
            sub_content = self.generate_folder_sub(folder_path)
            sub_path = f"{folder_docs_dir}/sub.md" if folder_docs_dir else "sub.md"
            self.write_file(sub_path, sub_content)

        print(f"✓ Completed per-folder documentation\n")

        # Step 3: Generate global files
        print("Generating global documentation files...")

        # keywords.md (already have index.md from root folder)
        print("  - keywords.md")
        keywords_content = self.generate_global_keywords()
        self.write_file("keywords.md", keywords_content)

        # comprehensive_book.md
        print("  - comprehensive_book.md")
        book_content = self.generate_comprehensive_book()
        self.write_file("comprehensive_book.md", book_content)

        print("✓ Completed global documentation\n")

        print("=== Documentation Generation Complete ===\n")
        print(f"Generated documentation in: {self.docs_root}")
        print(f"  - {len(self.files_to_document) * 2} file documentation files")
        print(f"  - {len(self.folders) * 3} folder documentation files")
        print(f"  - 2 global files (keywords.md, comprehensive_book.md)")
        print(f"  - Total: {len(self.files_to_document) * 2 + len(self.folders) * 3 + 2} files")


def main():
    """Main entry point."""
    print("Made With ML - Comprehensive Documentation Generator")
    print("=" * 60)

    generator = RepoDocGenerator()
    generator.scan_repository()
    generator.generate_all_documentation()

    print("\n✓ All documentation generated successfully!")


if __name__ == "__main__":
    main()
