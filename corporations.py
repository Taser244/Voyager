fictional_corporations = [
    "Aether Dynamics",
    "NovaCore Industries",
    "Helix Systems",
    "Quantum Forge",
    "Eclipse Technologies",
    "Orion Biolabs",
    "Crimson Horizon",
    "Titan Nexus",
    "Vertex Innovations",
    "Nebula Logistics",
    "Zenith Robotics",
    "Ironwood Consortium",
    "Aurora Analytics",
    "Blackstone Fabrication",
    "Phoenix Infrastructure",
    "Skyline Energy Group",
    "Obsidian Ventures",
    "Polaris Manufacturing",
    "Arcadia Cybernetics",
    "Lumen Strategic Solutions",
]

copro_stocks = {}

for i in range(len(fictional_corporations)):
    company = fictional_corporations[i]
    words = company.split()
    stock_name = words[0][:2].upper()
    if len(words) > 1:
        stock_name += words[1][0].upper()
    if len(words) > 2:
        stock_name = words[0][0].upper() + words[1][0].upper() + words[2][0].upper()
    copro_stocks[company] = stock_name

for key, value in copro_stocks.items():
    print(f"{key}: {value}")