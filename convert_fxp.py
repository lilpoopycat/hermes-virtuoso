#!/usr/bin/env python3
"""Convert Surge XT .fxp presets to .vstpreset format and .state files for DawDreamer."""

import struct
import os
import sys
from pedalboard import load_plugin

SURGE_VST3 = '/usr/lib/vst3/Surge XT.vst3'


def fxp_to_state(fxp_path, state_path):
    """Convert a Surge XT .fxp file to a DawDreamer-compatible .state file.
    
    Strategy: Use pedalboard to load Surge XT, construct a valid vstpreset
    from the FXP data, set it via preset_data, then capture the raw_state.
    """
    # Read FXP
    with open(fxp_path, 'rb') as f:
        fxp = f.read()
    fxp_chunk = fxp[60:]  # Skip FXP header → sub3 + XML
    
    # Load Surge XT and get the template preset_data format
    surge = load_plugin(SURGE_VST3)
    template_pd = surge.preset_data
    
    # Parse template to get structure
    chunk_list_offset = struct.unpack_from('<Q', template_pd, 40)[0]
    old_chunk_list = template_pd[chunk_list_offset:]
    
    # Build new preset_data with the FXP's sub3 chunk
    new_offset = 48 + len(fxp_chunk)
    new_header = template_pd[:40] + struct.pack('<Q', new_offset)
    
    # Rebuild chunk list pointing to new data
    count = struct.unpack_from('<I', old_chunk_list, 0)[0]
    new_chunk_list = struct.pack('<I', count)
    pos = 4
    for i in range(count):
        cid = old_chunk_list[pos:pos+4]
        new_chunk_list += cid
        new_chunk_list += struct.pack('<Q', 48)
        new_chunk_list += struct.pack('<Q', len(fxp_chunk))
        pos += 20
    
    new_pd = new_header + fxp_chunk + new_chunk_list
    
    # Set the preset data
    surge.preset_data = new_pd
    
    # Capture the raw_state (VC2! format)
    state = surge.raw_state
    
    # Save it
    os.makedirs(os.path.dirname(state_path) if os.path.dirname(state_path) else '.', exist_ok=True)
    with open(state_path, 'wb') as f:
        f.write(state)
    
    return len(state)


def batch_convert(fxp_paths, output_dir):
    """Convert multiple FXP files to .state files."""
    os.makedirs(output_dir, exist_ok=True)
    results = {}
    for fxp_path in fxp_paths:
        name = os.path.splitext(os.path.basename(fxp_path))[0]
        state_path = os.path.join(output_dir, f'{name}.state')
        try:
            size = fxp_to_state(fxp_path, state_path)
            results[name] = state_path
            print(f'  OK: {name} ({size} bytes)')
        except Exception as e:
            print(f'  FAIL: {name}: {e}')
            results[name] = None
    return results


if __name__ == '__main__':
    # Test with a kick
    fxp = '/usr/share/surge-xt/patches_3rdparty/TNMG/Drums/Kick - In Your Face.fxp'
    state = '/tmp/test_kick.state'
    
    print(f'Converting: {os.path.basename(fxp)}')
    try:
        size = fxp_to_state(fxp, state)
        print(f'Success! State: {size} bytes → {state}')
        
        # Verify with DawDreamer
        import dawdreamer as daw
        import numpy as np
        from scipy.io import wavfile
        
        engine = daw.RenderEngine(48000, 512)
        synth = engine.make_plugin_processor('kick', SURGE_VST3)
        
        # Check default
        p300 = synth.get_parameter(300)
        
        synth.load_state(state)
        
        p300_after = synth.get_parameter(300)
        print(f'Param 300 before: {p300:.4f}, after: {p300_after:.4f}')
        print(f'Changed: {abs(p300 - p300_after) > 0.001}')
        
        # Render
        synth.add_midi_note(60, 110, 0.0, 0.3)
        synth.add_midi_note(60, 110, 0.5, 0.3)
        engine.load_graph([(synth, [])])
        engine.render(2.0)
        audio = engine.get_audio()
        peak = np.max(np.abs(audio))
        print(f'Rendered peak: {peak:.4f}')
        wavfile.write('/tmp/kick_converted_final.wav', 48000, 
                      (audio.T * 32767).clip(-32767, 32767).astype(np.int16))
        print('Saved /tmp/kick_converted_final.wav')
        
    except Exception as e:
        print(f'Error: {e}')
        import traceback
        traceback.print_exc()
