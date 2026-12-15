import gzip
import xml.etree.ElementTree as ET

TARGET_CHANNELS = {
    "AAJ.TAK.in",
    "INDIA.TODAY.in",
}

def main():
    master_tv = ET.Element("tv", {"generator-info-name": "settop-box-epg"})
    added_channels = set()
    prog_count = 0

    with gzip.open("raw_in4.xml.gz", "rb") as gz:
        tree = ET.parse(gz)
        root = tree.getroot()

        for ch in root.findall("channel"):
            ch_id = ch.get("id")
            if ch_id in TARGET_CHANNELS and ch_id not in added_channels:
                master_tv.append(ch)
                added_channels.add(ch_id)

        for prog in root.findall("programme"):
            if prog.get("channel") in TARGET_CHANNELS:
                master_tv.append(prog)
                prog_count += 1

    print(f"Done! {len(added_channels)} channels aur {prog_count} programmes save hue.")

    output_tree = ET.ElementTree(master_tv)
    ET.indent(output_tree, space="  ", level=0)

    output_tree.write("epg.xml", encoding="utf-8", xml_declaration=True)
    with gzip.open("epg.xml.gz", "wb") as f_gz:
        output_tree.write(f_gz, encoding="utf-8", xml_declaration=True)

if __name__ == "__main__":
    main()
