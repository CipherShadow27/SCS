/SCS/                                            # Shadow Core Security
├── assets/                                # Recursos visuales y auditivos
│   ├── audio/
│   ├── fonts/
│   └── img/ (trinityox/cpx, pnx, tnx, xnx)
├── brain/                                   # El Cerebro: Lógica de IA (Ollama)
│   ├── llm_manager.py        # Puente entre Python y Ollama
│   ├── models_config.py      # Definición de modelos (Qwen, DeepSeek, Llama3)
│   └── prompts/                     # System Prompts (La "personalidad" de cada IA)
│       ├── pnx_system.txt
│       ├── xnx_system.txt
│       └── cpx_system.txt
├── config/                                 # Configuración del entorno
├── core/                                   # El "Kernel" del proyecto (app, loader, manager)
├── data/                                  # JSON, frases y base de datos
├── logic/                                  # El puente (El orquestador)
│   ├── ai_orchestrator.py  # Decide qué IA se usa según la tarea
│   ├── executor.py               # Ejecuta scripts de /TrinityOX/
│   └── network.py                # Lógica de red (VPN, Proxy)
├── TrinityOX/                        # El "Músculo": Scripts de sistema (Bash)
├── lib/                                      # Librerias para Bash
│   ├── common.sh               # Funciones generales (logs, colores, validación)
│   ├── network.sh                # Funciones de red (check_internet, proxy_check)
│   └── security.sh                 # Funciones de hardening/seguridad (root_check, etc.)
│── pnx/                                   # Módulos PrimeNodeX
│── xnx/                                    # Módulos XentinelX
│── cpx/                                    # Módulos CypherX
│── vault/                                 # "Labs_of_Hell" (Cuarentena y Forense)
│   ├── quarantine/               # Muestras analizadas
│   └── forensic_logs/          # Evidencia
├── ui/                                       # Todo lo visual (Screens, widgets, animations)
└── main.py                            # El "Creador" (Punto de entrada)

.
├── assets
│   ├── audio
│   │   └── access.mp3
│   ├── fonts
│   │   ├── Font-Regular.ttf
│   │   ├── JetBrainsMono.ttf
│   │   ├── M+1CodeNerdFontMono-Regular.ttf
│   │   ├── Orbitron-Regular.ttf
│   │   └── Roboto-Regular.ttf
│   └── img
│       ├── background
│       ├── favicon
│       ├── logo_bsl
│       └── trinityox
├── brain
│   ├── llm_manager.py
│   └── prompts
│       ├── cpx_system.txt
│       ├── pnx_system.txt
│       └── xnx_system.txt
├── config
│   ├── project_info.py
│   ├── __pycache__
│   │   └── settings.cpython-313.pyc
│   ├── settings.py
│   └── themes.py
├── core
│   ├── app.py
│   ├── asset_loader.py
│   ├── constants.py
│   ├── logger.py
│   ├── resource_manager.py
│   └── screen_manager.py
├── data
│   ├── network_tips.json
│   └── phrases.json
├── db
│   ├── authorized_nodes.txt
│   └── users.db
├── docs
│   ├── architecture.md
│   ├── changelog.md
│   ├── devlog.md
│   ├── README.md
│   └── roadmap.md
├── libs_cache
├── logic
│   ├── ai_orchestrator.py
│   ├── auth.py
│   ├── executor.py
│   └── network.py
├── logs
│   ├── auth.log
│   ├── scs_audit.log
│   └── scs_system.log
├── main.py
├── requirements.txt
├── tests
│   ├── test_auth.py
│   ├── test_auth.sh
│   └── test_lib.sh
├── text
├── TrinityOX
│   ├── cpx
│   │   ├── cpx_check.sh
│   │   ├── cpx_ghost
│   │   └── cpx_shield.sh
│   ├── db
│   ├── lib
│   │   ├── common.sh
│   │   ├── network.sh
│   │   └── security.sh
│   ├── pnx
│   ├── vault
│   │   ├── forensic_logs
│   │   └── quarantine
│   └── xnx
└── ui
    ├── reutilizables
    │   └── animations
    ├── screens
    │   ├── cypherx.py
    │   ├── dashboard.py
    │   ├── login.py
    │   ├── primenodex.py
    │   ├── system_node.py
    │   ├── welcome.py
    │   └── xentinelx.py
    ├── transiciones
    │   └── dialogs
    └── widgets
        ├── loading.py
        ├── neon_entry.py
        ├── sidebar.py
        └── terminal.py
