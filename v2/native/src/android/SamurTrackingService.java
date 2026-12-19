package com.uptobe.navegacionpersonal;
import android.Manifest;
import android.app.*;
import android.content.*;
import android.content.pm.PackageManager;
import android.content.pm.ServiceInfo;
import android.location.*;
import android.os.*;
import com.getcapacitor.JSObject;
import org.json.JSONObject;

public class SamurTrackingService extends Service implements LocationListener {
    static volatile JSObject latest;
    static volatile boolean running = false;
    static volatile boolean uiVisible = false;
    static volatile long backgroundFixes = 0;
    static volatile String error;
    private LocationManager manager;
    private static final String CHANNEL = "samur_tracking";
    @Override public IBinder onBind(Intent intent) { return null; }
    @Override public int onStartCommand(Intent intent, int flags, int startId) {
        if(intent == null || "STOP".equals(intent.getAction())) { stopSelf(); return START_NOT_STICKY; }
        if(running) return START_NOT_STICKY;
        latest=null; error=null; backgroundFixes=0;
        try {
            NotificationManager nm = getSystemService(NotificationManager.class);
            if(Build.VERSION.SDK_INT>=26) nm.createNotificationChannel(new NotificationChannel(CHANNEL,"Seguimiento GPS",NotificationManager.IMPORTANCE_LOW));
            PendingIntent stop = PendingIntent.getService(this,1,new Intent(this,SamurTrackingService.class).setAction("STOP"),PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT);
            PendingIntent open = PendingIntent.getActivity(this,2,new Intent(this,MainActivity.class),PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT);
            Notification.Builder builder=Build.VERSION.SDK_INT>=26?new Notification.Builder(this,CHANNEL):new Notification.Builder(this);
            Notification n = builder.setSmallIcon(android.R.drawable.ic_menu_mylocation).setContentTitle("Ubicación de prueba activa").setContentText("Seguimiento local · no apto para emergencias").setOngoing(true).setContentIntent(open).addAction(new Notification.Action.Builder(null,"Detener GPS",stop).build()).build();
            if(Build.VERSION.SDK_INT>=29) startForeground(620,n,ServiceInfo.FOREGROUND_SERVICE_TYPE_LOCATION); else startForeground(620,n);
            if(checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)!=PackageManager.PERMISSION_GRANTED) throw new SecurityException("Permiso de ubicación precisa denegado");
            manager = getSystemService(LocationManager.class);
            boolean registered=false;
            for(String provider : new String[]{LocationManager.GPS_PROVIDER,LocationManager.NETWORK_PROVIDER}) if(manager.isProviderEnabled(provider)) {manager.requestLocationUpdates(provider,1000L,0f,this,Looper.getMainLooper());registered=true;}
            if(!registered) throw new IllegalStateException("Servicios de ubicación desactivados");
            running=true;
        } catch(Exception e) {error=e.getMessage();running=false;stopSelf();}
        return START_NOT_STICKY;
    }
    @Override public void onLocationChanged(Location l) {
        if(!running||!l.hasAccuracy()||l.getAccuracy()<0||Math.abs(System.currentTimeMillis()-l.getTime())>15000) return;
        JSObject c=new JSObject();c.put("latitude",l.getLatitude());c.put("longitude",l.getLongitude());c.put("accuracy",l.getAccuracy());c.put("altitude",l.hasAltitude()?l.getAltitude():JSONObject.NULL);c.put("altitudeAccuracy",Build.VERSION.SDK_INT>=26&&l.hasVerticalAccuracy()?l.getVerticalAccuracyMeters():JSONObject.NULL);c.put("speed",l.hasSpeed()?l.getSpeed():JSONObject.NULL);c.put("heading",l.hasBearing()?l.getBearing():JSONObject.NULL);
        JSObject p=new JSObject();p.put("coords",c);p.put("timestamp",l.getTime());latest=p;error=null;if(!uiVisible)backgroundFixes++;
    }
    @Override public void onProviderDisabled(String provider) { if(manager!=null&&!manager.isProviderEnabled(LocationManager.GPS_PROVIDER)&&!manager.isProviderEnabled(LocationManager.NETWORK_PROVIDER)){error="Servicios de ubicación desactivados";latest=null;} }
    @Override public void onProviderEnabled(String provider) {}
    @Override public void onStatusChanged(String provider,int status,Bundle extras) {}
    @Override public void onTaskRemoved(Intent rootIntent) { stopSelf();super.onTaskRemoved(rootIntent); }
    @Override public void onDestroy() { if(manager!=null)manager.removeUpdates(this);running=false;latest=null;stopForeground(STOP_FOREGROUND_REMOVE);super.onDestroy(); }
}
