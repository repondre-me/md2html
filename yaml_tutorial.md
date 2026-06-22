# YAML Tutorial: What It Is, How It Works, and What It Works With

## What Is YAML and What Does It Do?

### The Basics

**YAML** (YAML Ain't Markup Language) is a human-readable data serialization format. Despite its name, it's not primarily a markup language like XML or HTML—it's a **data format** designed to store and transmit data in a way that's easy for humans to read and write.

> **File extension**: YAML files use `.yaml` (preferred) or `.yml` (legacy). Both are valid, but modern tools and the spec recommend `.yaml`.
>
> **Current version**: YAML 1.2.2 (October 2021). The full specification is available at [yaml.org/spec/1.2.2/](https://yaml.org/spec/1.2.2/). Some older libraries (e.g., PyYAML, libyaml) still implement YAML 1.1, so check which version your tools support.

### What YAML Does

YAML serves as a **structured data format** that:

- **Stores configuration** for applications, services, and infrastructure
- **Exchanges data** between different systems and programming languages
- **Documents information** in a structured, readable format
- **Simplifies complex data** with clean indentation instead of brackets and braces

### Common Use Cases

| Use Case | Examples |
|----------|----------|
| **Configuration Files** | Docker, Kubernetes, CI/CD pipelines |
| **Data Exchange** | API responses, data sharing between apps |
| **Documentation** | Markdown-like configuration docs |
| **Testing** | Test fixtures and mock data |

---

## How YAML Works

### Core Syntax

#### 1. Basic Structure

YAML uses **indentation** to define structure, not braces or brackets:

```yaml
# Key-value pairs use colons
name: John Doe
age: 30
city: New York

# Lists use hyphens
hobbies:
  - reading
  - coding
  - hiking
```

#### 2. Data Types

##### Strings
- Plain strings (simple, no special characters):
  ```yaml
  name: John
  ```

- Quoted strings (for special characters or spaces):
  ```yaml
  address: "123 Main St, Apt 4B"
  regex: "^[a-z]+$"
  ```

##### Numbers
- Integers:
  ```yaml
  count: 42
  ```

- Floats:
  ```yaml
  price: 19.99
  ```


##### Booleans
- `true` or `false` (case-insensitive):
  ```yaml
  active: true
  enabled: FALSE
  ```

  > **YAML 1.1 gotcha**: In YAML 1.1 (used by PyYAML, libyaml), `yes`, `no`, `on`, and `off` are also treated as booleans. This famously causes the **"Norway problem"** where `no: NO` is parsed as `false`. YAML 1.2 removed this ambiguity — only `true`/`false` are booleans. Use `"yes"` or `"no"` quoted strings if you need literal values.

##### Null Values
- `null`, `~`, or empty value:
  ```yaml
  optional_field: null
  another: ~
  ```

#### 3. Collections

##### Mappings (Dictionaries/Objects)
Key-value pairs:
```yaml
user:
  name: Alice
  email: alice@example.com
  age: 28

# Nested mappings
address:
  city: London
  country: UK
  zip: SW1A 1AA
```

##### Sequences (Lists/Arrays)
Ordered lists using hyphens:
```yaml
fruits:
  - apple
  - banana
  - cherry

# Nested sequences
matrix:
  - [1, 2, 3]
  - [4, 5, 6]
  - [7, 8, 9]
```

##### Mixed Collections
```yaml
person:
  name: Bob
  scores:
    - math: 95
    - science: 87
    - history: 82
```

#### Flow Style (Inline Syntax)

YAML also supports flow style with JSON-like brackets for more compact notation:

```yaml
# Flow sequence (inline list)
fruits: [apple, banana, cherry]

# Flow mapping (inline key-value)
address: {city: London, country: UK}

# Nested flow style
matrix: [[1, 2], [3, 4]]
profile: {name: Alice, scores: {math: 95, science: 87}}
```

Flow style is useful for simple, short collections where block indentation would be overly verbose.

#### 4. Comments

Comments start with `#` and extend to the end of the line:
```yaml
# This is a comment
database:
  host: localhost  # inline comment
  port: 5432
  # Another comment
```

**Important**: Comments cannot appear inside quotes.

#### 5. Multi-line Strings (Block Scalars)

YAML provides two block scalar styles for long strings, indicated by a `|` (literal) or `>` (folded) after the key's colon.

##### Literal Block Scalar (`|`)

Newlines are preserved exactly:

```yaml
description: |
  This is line one.
  This is line two.
  This is line three.
```

Parsed as: `"This is line one.\nThis is line two.\nThis is line three.\n"`

##### Folded Block Scalar (`>`)

Newlines are converted to spaces (folded):

```yaml
description: >
  This is a long
  line that will be
  folded into one.
```

Parsed as: `"This is a long line that will be folded into one.\n"`

##### Chomping Indicators

Control trailing newline behavior:

| Indicator | Behavior | Example |
|-----------|----------|---------|
| (none) | **Clip** — keep final newline | `\|` |
| `+` | **Keep** — keep all newlines after content | `\|+` |
| `-` | **Strip** — remove final newline | `\|-` |

```yaml
# Strip (no trailing newline)
code: |-
  if (true) {
    return 1;
  }

# Keep (all trailing newlines preserved)
poem: |+
  Roses are red,
  Violets are blue.

  YAML is neat.
```

See the interactive guide at [yaml-multiline.info](https://yaml-multiline.info/) for more examples.

#### 6. Anchors, Aliases, and Tags

##### Anchors and Aliases
Reuse complex structures:
```yaml
# Define an anchor
defaults: &defaults
  timeout: 30
  retries: 3

# Use the alias
service1:
  <<: *defaults
  name: Service A

service2:
  <<: *defaults
  name: Service B
```

##### Quoting Rules
- Single quotes `'...'`: No escape processing
- Double quotes `"..."`: Escape processing enabled
- Unquoted: Simple words only

```yaml
# Single quotes - literal
path: '/home/user/file.txt'

# Double quotes - escape special chars
regex: ".*"
```

---

## What YAML Works With

### 1. Configuration Management Tools

#### Docker & Containerization
```yaml
# docker-compose.yml
version: '3.8'
services:
  web:
    image: nginx:latest
    ports:
      - "80:80"
    volumes:
      - ./html:/usr/share/nginx/html
    environment:
      - DATABASE_URL=postgres://db:5432/app
```

#### Kubernetes
```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: my-app
spec:
  replicas: 3
  selector:
    matchLabels:
      app: my-app
  template:
    metadata:
      labels:
        app: my-app
    spec:
      containers:
        - name: app
          image: myapp:v1.0
          ports:
            - containerPort: 8080
```

#### CI/CD (GitHub Actions, GitLab CI)
```yaml
# .github/workflows/ci.yml
name: CI Pipeline
on:
  push:
    branches: [main]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - run: npm test
```

#### Ansible
```yaml
# playbook.yml
- name: Deploy web application
  hosts: webservers
  become: yes
  vars:
    app_port: 8080
    app_env: production
  tasks:
    - name: Install nginx
      apt:
        name: nginx
        state: present
    - name: Copy site config
      template:
        src: nginx.conf.j2
        dest: /etc/nginx/sites-available/myapp
    - name: Ensure nginx is running
      service:
        name: nginx
        state: started
```

### 2. Programming Languages

#### Python
```python
import yaml

# Load YAML file
with open('config.yaml') as f:
    config = yaml.safe_load(f)

# Access data
print(config['database']['host'])

# Write YAML
with open('output.yaml', 'w') as f:
    yaml.dump(data, f)
```

> **Always use `safe_load()`** in production. The `yaml.load()` function can execute arbitrary Python code. PyYAML also supports `yaml.safe_load()` and `yaml.safe_dump()` for secure parsing. Rule of thumb: never use bare `yaml.load()` without a `Loader=` argument.

#### Java
SnakeYAML and SnakeYAML Engine are the most popular YAML libraries for Java. Libraries for 40+ languages are listed at [yaml.org/libraries/](https://yaml.org/libraries/).

#### Node.js
```javascript
const yaml = require('js-yaml');

// Load
const data = yaml.load(fs.readFileSync('config.yaml', 'utf8'));

// Dump
const yamlString = yaml.dump(data);
```

#### Go
```go
import "gopkg.in/yaml.v3"

var config Config
err := yaml.Unmarshal(yamlData, &config)
```

### 3. Tools and Utilities

#### YAML Validators
- **yamllint**: Linting for YAML files
  ```bash
  yamllint config.yaml
  ```

- **JSON Schema validation**: YAML can be validated against JSON Schema using tools like [pykwalify](https://github.com/Grokzen/pykwalify) or [kwalify](https://www.rubydoc.info/gems/kwalify/)

- **yq**: Query and transform YAML (like jq for YAML)
  ```bash
  yq '.database.host' config.yaml
  yq '.database.port = 5433' config.yaml
  ```

#### Formatters
- **prettier**: With YAML plugin
  ```bash
  prettier --plugin=@prettier/plugin-yaml config.yaml
  ```

- **yamlfixer**: Automates fixing yamllint-reported issues
  ```bash
  yamlfixer config.yaml
  ```

- **yamltidy**: Tidy and reformat YAML files
  ```bash
  yamltidy config.yaml --write
  ```

#### Online Tools & Resources
- **[YAML Playground](https://play.yaml.com/)**: Try YAML interactively, compare parser outputs
- **[yaml-multiline.info](https://yaml-multiline.info/)**: Interactive guide to YAML multi-line strings
- **[yaml.info](https://yaml.info/)**: YAML documentation, tutorial, and library reference
- **[yamldiff.com](https://yamldiff.com/)**: Compare two YAML documents semantically

#### Editors
- **VS Code**: Native YAML IntelliSense
- **Sublime Text**: YAML package
- **Vim/Neovim**: YAML plugins

### 4. JSON and XML

#### YAML to JSON Conversion
```yaml
# YAML
name: John
age: 30
hobbies:
  - reading
  - coding
```

```json
// JSON equivalent
{
  "name": "John",
  "age": 30,
  "hobbies": ["reading", "coding"]
}
```

**Tools for conversion:**
```bash
# Using yq
yq '.' config.yaml > output.json

# Using Python
import yaml
import json
with open('config.yaml') as f:
    data = yaml.safe_load(f)
with open('config.json', 'w') as f:
    json.dump(data, f)
```

#### YAML vs JSON Comparison

| Feature | YAML | JSON |
|---------|------|------|
| Syntax | Indentation | Braces/Brackets |
| Readability | High | Medium |
| Comments | ✅ Supported | ❌ Not supported |
| Anchors | ✅ Yes | ❌ No |
| Nested complexity | Easy | Verbose |
| Data types | Rich | Limited |

### 5. Other Formats

#### TOML (Tom's Obvious, Minimal Language)
```toml
# Similar to YAML but different syntax
[database]
host = "localhost"
port = 5432

[server]
name = "myapp"
```


---

## Best Practices

### Do's

✅ **Use consistent indentation** (2 spaces is standard)
```yaml
database:
  host: localhost
  port: 5432
```

✅ **Use comments for complex logic**
```yaml
# Production database configuration
production:
  database:
    host: ${DB_HOST}  # Environment variable
    port: 5432
```

✅ **Quote strings with special characters**
```yaml
path: "/home/user/file.txt"
regex: "^[a-z]+$"
```

### Don'ts

❌ **Don't use tabs** (use 2 spaces)
❌ **Don't mix indentation styles**
❌ **Don't assume unquoted values keep their format** (YAML auto-detects types)
```yaml
# ❌ These values may not be what you expect
zip: 02134         # becomes integer 2134, leading zero dropped
version: 1.0       # becomes float 1.0, not string "1.0"
value: 0o10        # becomes integer 8 (octal), not string "0o10"
```

❌ **Don't nest too deeply** (max 3-4 levels)
```yaml
# ❌ Too deep
level1:
  level2:
    level3:
      level4:
        value: data
```


---

## Further Reading & References

- **YAML Specification 1.2.2**: [yaml.org/spec/1.2.2/](https://yaml.org/spec/1.2.2/) — The official language spec
- **YAML Official Site**: [yaml.org](https://yaml.org/) — Spec, libraries, tools, and news
- **About YAML**: [yaml.org/about/](https://yaml.org/about/) — History, goals, and key features
- **YAML Libraries**: [yaml.org/libraries/](https://yaml.org/libraries/) — YAML libraries for 40+ programming languages
- **YAML Tools**: [yaml.org/tools/](https://yaml.org/tools/) — Linters, validators, parsers, and CLI tools
- **YAML Learn**: [yaml.info/learn/](https://yaml.info/learn/) — Tutorial and in-depth YAML reference
- **YAML Playground**: [play.yaml.com](https://play.yaml.com/) — Interactive YAML testing and comparison
- **YAML Multiline**: [yaml-multiline.info](https://yaml-multiline.info/) — Guide to block scalar strings
- **YAML Spec on GitHub**: [github.com/yaml/yaml-spec](https://github.com/yaml/yaml-spec)
- **YAML Test Suite**: [github.com/yaml/yaml-test-suite](https://github.com/yaml/yaml-test-suite)
