import json
import random
def read_and_parse_ts_file(file_path):
    """
    Reads the ts file and parses it into a list of blocks.
    Each block is a dict with a "header" string and a "data" list.
    The data list contains dictionaries with keys "value" and "date".
    A line is considered a header if it does not have exactly two tokens that can constitute a data pair.
    """
    blocks = []
    current_block = None

    with open(file_path, "r") as f:
        for line in f:
            stripped = line.rstrip("\n")
            # Skip empty lines
            if not stripped.strip():
                continue

            tokens = stripped.split()
            # A data line should have exactly 2 tokens and first token convertible to float.
            is_data_line = False
            if len(tokens) == 2:
                try:
                    float(tokens[0])
                    is_data_line = True
                except ValueError:
                    is_data_line = False

            if not is_data_line:
                # treat line as header.
                # if there is an ongoing block, append it to blocks.
                if current_block is not None:
                    blocks.append(current_block)
                current_block = {"header": stripped, "data": []}
            else:
                # data token
                if current_block is None:
                    # in case file starts with a data line, create a block with an empty header.
                    current_block = {"header": "", "data": []}
                current_block["data"].append({"value": tokens[0], "date": tokens[1]})
    if current_block is not None:
        blocks.append(current_block)
    return blocks

def write_json_file(blocks, json_path):
    """
    Writes out the blocks data structure as JSON.
    """
    with open(json_path, "w") as jf:
        json.dump(blocks, jf, indent=2)

def rewrite_ts_file(file_path, blocks):
    """
    Rewrites the ts file from the blocks data structure.
    The function reconstructs the original structure by writing the header
    and then each data pair on a new line.
    """
    with open(file_path, "w") as f:
        for block in blocks:
            # Write header line
            f.write(block["header"] + "\n")
            # Write each data line in the block.
            for pair in block["data"]:
                f.write(f"{pair['value']} {pair['date']}\n")
def rewrite_ts_file_with_added_randomnumber_for_testing_ensemble(file_path, blocks):
    """
    Rewrites the ts file from the blocks data structure.
    The function reconstructs the original structure by writing the header
    and then each data pair on a new line.
    """
    with open(file_path, "w") as f:
        for block in blocks:
            # Write header line
            f.write(block["header"] + "\n")
            # Write each data line in the block.
            for pair in block["data"]:
                f.write(f"{str(round(float(pair['value'])+random.random(),6))} {pair['date']}\n")

if __name__ == "__main__":
    # Example usage:
    ts_path = "testData/mmdn6grl_ensemble_base/ts_original.txt"
    json_output_path = "ts_original.json"

    # Parse the original file.
    blocks = read_and_parse_ts_file(ts_path)
    
    # # Write JSON output.
    # write_json_file(blocks, json_output_path)
    # print(f"JSON file saved to {json_output_path}")

    # To rewrite the original file with the parsed blocks (if modified or for verification),
    # uncomment the following lines:
    # ts_path2 = "ts_original_from_json.txt"
    # rewrite_ts_file(ts_path2, blocks)
    # print(f"File has been rewritten to {ts_path2}")


    
    enesemble_num = 3
    for i in range(enesemble_num):
        ts_path3 = f"ts_original_from_json_for_ensemble_{i}.txt"
        rewrite_ts_file_with_added_randomnumber_for_testing_ensemble(ts_path3, blocks)

    print(f"File has been rewritten to {ts_path3}")