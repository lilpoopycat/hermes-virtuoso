#!/usr/bin/env python3
"""Convert Surge XT .fxp to DawDreamer .state files using pedalboard."""
import struct, os, sys

SURGE_VST3 = '/usr/lib/vst3/Surge XT.vst3'
SURGE_CLASS_ID = b'ABCDEF019182FAEB566D624153675854'


def build_vstpreset(fxp_path):
    """Build a valid .vstpreset from a Surge XT .fxp file."""
    with open(fxp_path, 'rb') as f:
        fxp = f.read()
    
    # FXP: 60-byte header, then Surge chunk (sub3 header + XML)
    component_data = fxp[60:]
    
    # vstpreset format:
    # Header: 'VST3'(4) + version_u32(4) + classID_ascii(32) + chunkListOffset_u64(8) = 48 bytes
    # Component state data (variable)
    # Controller state data (can be empty)
    # Chunk list: 'List'(4) + count_i32(4) + entries[id(4) + offset_u64(8) + size_u64(8)]
    
    comp_offset = 48
    comp_size = len(component_data)
    # Controller state is empty, but we need to note where it would start
    cont_offset = comp_offset + comp_size
    cont_size = 0
    
    chunk_list_offset = cont_offset  # chunk list starts right after data
    
    # Build chunk list
    chunk_list = b'List'
    chunk_list += struct.pack('<i', 2)  # 2 entries
    # Comp entry
    chunk_list += b'Comp'
    chunk_list += struct.pack('<q', comp_offset)
    chunk_list += struct.pack('<q', comp_size)
    # Cont entry
    chunk_list += b'Cont'
    chunk_list += struct.pack('<q', cont_offset)
    chunk_list += struct.pack('<q', cont_size)
    
    # Build header
    header = b'VST3'
    header += struct.pack('<I', 1)  # version
    header += SURGE_CLASS_ID
    header += struct.pack('<Q', chunk_list_offset)
    
    return header + component_data + chunk_list


def fxp_to_state(fxp_path, state_path):
    """Convert FXP → vstpreset → load in pedalboard → save raw_state."""
    from pedalboard import load_plugin
    
    vstpreset = build_vstpreset(fxp_path)
    
    # Write temp vstpreset
    tmp = state_path + '.vstpreset'
    with open(tmp, 'wb') as f:
        f.write(vstpreset)
    
    # Load in pedalboard
    surge = load_plugin(SURGE_VST3)
    surge.load_preset(tmp)
    
    # Capture state
    state = surge.raw_state
    with open(state_path, 'wb') as f:
        f.write(state)
    
    os.unlink(tmp)
    return len(state)


if __name__ == '__main__':
    fxp = sys.argv[1] if len(sys.argv) > 1 else '/usr/share/surge-xt/patches_3rdparty/TNMG/Drums/Kick - In Your Face.fxp'
    out = sys.argv[2] if len(sys.argv) > 2 else '/tmp/test_preset.state'
    
    print(f'Converting: {os.path.basename(fxp)}')
    
    # First just build and verify the vstpreset format
    vp = build_vstpreset(fxp)
    print(f'vstpreset: {len(vp)} bytes')
    
    # Write it for inspection
    with open('/tmp/test.vstpreset', 'wb') as f:
        f.write(vp)
    
    # Compare format with pedalboard's native output
    from pedalboard import load_plugin
    surge = load_plugin(SURGE_VST3)
    native = surge.preset_data
    
    print(f'\nNative preset_data: {len(native)} bytes')
    print(f'Our vstpreset:      {len(vp)} bytes')
    print(f'Native header: {native[:48].hex()}')
    print(f'Our header:    {vp[:48].hex()}')
    
    # Compare chunk lists
    native_clo = struct.unpack_from('<Q', native, 40)[0]
    our_clo = struct.unpack_from('<Q', vp, 40)[0]
    print(f'\nNative chunk list at {native_clo}: {native[native_clo:native_clo+48].hex()}')
    print(f'Our chunk list at {our_clo}:    {vp[our_clo:our_clo+48].hex()}')
    
    # Try loading
    print('\nAttempting load_preset...')
    try:
        surge.load_preset('/tmp/test.vstpreset')
        print(f'SUCCESS! osc1_type = {surge.a_osc_1_type}')
    except Exception as e:
        print(f'Failed: {e}')
