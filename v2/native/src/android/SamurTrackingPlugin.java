package com.uptobe.navegacionpersonal;
import android.Manifest;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.os.Build;
import com.getcapacitor.*;
import com.getcapacitor.annotation.CapacitorPlugin;

@CapacitorPlugin(name="SamurTracking")
public class SamurTrackingPlugin extends Plugin {
    @PluginMethod public void start(PluginCall call) {
        if(getContext().checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)!=PackageManager.PERMISSION_GRANTED){call.reject("Permiso de ubicación precisa denegado","DENIED");return;}
        try { SamurTrackingService.error=null; Intent i=new Intent(getContext(),SamurTrackingService.class);if(Build.VERSION.SDK_INT>=26)getContext().startForegroundService(i);else getContext().startService(i);call.resolve(); } catch(Exception e){call.reject("No se pudo iniciar el servicio GPS",e);}
    }
    @PluginMethod public void stop(PluginCall call) {getContext().stopService(new Intent(getContext(),SamurTrackingService.class));call.resolve();}
    @PluginMethod public void latest(PluginCall call) {JSObject r=new JSObject();r.put("running",SamurTrackingService.running);r.put("backgroundFixes",SamurTrackingService.backgroundFixes);if(SamurTrackingService.latest!=null)r.put("position",SamurTrackingService.latest);if(SamurTrackingService.error!=null)r.put("error",SamurTrackingService.error);call.resolve(r);}
}
