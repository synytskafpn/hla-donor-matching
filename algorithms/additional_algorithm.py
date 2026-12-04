result_0 = {}
data = {
    "Людина 1": {
        "Донор 1": 10,
        "Донор 2": 9
    },
    "Людина 2": {
        "Донор 1": 9,
        "Донор 2": 4
    },
    "Людина 3": {
        "Донор 3": 8
    },
    "Людина 4": {
        "Донор 3": 9,
        "Донор 4": 7,
        "Донор 5": 6
    },
    "Людина 5": {
        "Донор 4": 10,
        "Донор 5": 8,
        "Донор 6": 5,
        "Донор 7": 3
    },
    "Людина 6": {
        "Донор 5": 9,
        "Донор 6": 8
    },
    "Людина 7": {
        "Донор 6": 7,
        "Донор 7": 7,
        "Донор 8": 4,
        "Донор 9": 2,
        "Донор 10": 1
    },
    "Людина 8": {
        "Донор 7": 9,
        "Донор 8": 6,
        "Донор 9": 5
    },
    "Людина 9": {
        "Донор 9": 10,
        "Донор 8": 8,
        "Донор 10": 7
    },
    "Людина 10": {
        "Донор 9": 9
    }
}

def dell(name, donor, inf):
    inf.pop(name)
    for el in inf.values():
        el.pop(donor, None)

def only_one(inf):
    result = {}
    while True:
        found = False
        for i, el in inf.items():
            if len(el) == 1:
                j = next(iter(el))
                result[i] = j
                dell(i, j, inf)
                found = True
                break
        if not found:
            break
    return result

def split_components(inf):

    
result_0 = only_one(data)
print(result_0)