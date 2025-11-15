# Documentation for `deploy/jobs/`

## Role in the Project


This directory contains job definitions for running ML workloads (training, tuning, evaluation) as batch jobs
in production. Jobs are defined using YAML configurations compatible with Ray and Anyscale.


## Key Concepts

Core concepts and patterns used in this folder.

## Important Files

### workloads.sh

Shell script

[View detailed documentation](./workloads.sh_docs.md)

### workloads.yaml

YAML configuration file

[View detailed documentation](./workloads.yaml_docs.md)


## Data Flows & Interactions

This folder interacts with other components of the system through well-defined interfaces:

Data flows through this folder as part of the overall system.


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

- [Root directory](../doc.md)
- [madewithml/](../../../madewithml/doc.md)


---

*This documentation was automatically generated as part of the comprehensive repository documentation system.*
