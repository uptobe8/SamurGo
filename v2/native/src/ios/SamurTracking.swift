import Foundation
import UIKit
import CoreLocation
import Capacitor

@objc(SamurTrackingPlugin)
public class SamurTrackingPlugin: CAPPlugin, CAPBridgedPlugin, CLLocationManagerDelegate {
    public let identifier = "SamurTrackingPlugin"
    public let jsName = "SamurTracking"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "start", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "stop", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "latest", returnType: CAPPluginReturnPromise)
    ]
    private var manager: CLLocationManager?
    private var last: [String: Any]?
    private var running = false
    private var backgroundFixes = 0
    private var message: String?
    @objc func start(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            guard UIApplication.shared.applicationState == .active else { call.reject("Inicia el GPS con la aplicación visible."); return }
            let m = self.manager ?? CLLocationManager()
            self.manager = m; m.delegate = self
            guard CLLocationManager.locationServicesEnabled(), m.authorizationStatus == .authorizedAlways || m.authorizationStatus == .authorizedWhenInUse else { call.reject("Permiso de ubicación denegado", "DENIED"); return }
            self.last = nil; self.message = nil; self.backgroundFixes = 0
            m.desiredAccuracy = kCLLocationAccuracyBestForNavigation
            m.distanceFilter = kCLDistanceFilterNone
            m.activityType = .automotiveNavigation
            m.pausesLocationUpdatesAutomatically = false
            m.allowsBackgroundLocationUpdates = true
            m.showsBackgroundLocationIndicator = true
            self.running = true
            m.startUpdatingLocation()
            call.resolve()
        }
    }
    @objc func stop(_ call: CAPPluginCall) { DispatchQueue.main.async { self.stopTracking(); call.resolve() } }
    private func stopTracking() { manager?.stopUpdatingLocation(); manager?.allowsBackgroundLocationUpdates = false; running = false; last = nil }
    @objc func latest(_ call: CAPPluginCall) { DispatchQueue.main.async { var data: [String: Any] = ["running": self.running, "backgroundFixes": self.backgroundFixes]; if let p = self.last { data["position"] = p }; if let e = self.message { data["error"] = e }; call.resolve(data) } }
    public func locationManager(_ manager: CLLocationManager, didUpdateLocations locations: [CLLocation]) {
        guard running, let loc = locations.last, loc.horizontalAccuracy >= 0, abs(loc.timestamp.timeIntervalSinceNow) < 15 else { return }
        let c: [String: Any] = ["latitude":loc.coordinate.latitude,"longitude":loc.coordinate.longitude,"accuracy":loc.horizontalAccuracy,"altitude":loc.verticalAccuracy >= 0 ? loc.altitude as Any : NSNull(),"altitudeAccuracy":loc.verticalAccuracy >= 0 ? loc.verticalAccuracy as Any : NSNull(),"speed":loc.speed >= 0 ? loc.speed as Any : NSNull(),"heading":loc.course >= 0 ? loc.course as Any : NSNull()]
        last = ["coords":c,"timestamp":loc.timestamp.timeIntervalSince1970*1000]; message = nil
        if UIApplication.shared.applicationState != .active { backgroundFixes += 1 }
        if let position = last { notifyListeners("position", data:position) }
    }
    public func locationManager(_ manager: CLLocationManager, didFailWithError error: Error) { message = error.localizedDescription; last = nil; notifyListeners("trackingError",data:["message":message ?? "GPS no disponible"]) }
    public func locationManagerDidChangeAuthorization(_ manager: CLLocationManager) { if running && manager.authorizationStatus != .authorizedAlways && manager.authorizationStatus != .authorizedWhenInUse { stopTracking(); message = "Permiso denegado"; notifyListeners("trackingError", data:["message":"Permiso denegado"]) } }
}

@objc(SamurViewController)
public class SamurViewController: CAPBridgeViewController {
    override open func capacitorDidLoad() { bridge?.registerPluginInstance(SamurTrackingPlugin()) }
}
