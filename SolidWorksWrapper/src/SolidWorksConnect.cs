using SolidWorks.Interop.sldworks;
using System.Runtime.InteropServices;

namespace SolidWorksWrapper
{
    public class SolidWorksConnect
    {
        private static ISldWorks? _swApp;

        [DllImport("oleaut32.dll", PreserveSig = false)]
        private static extern void GetActiveObject(ref Guid rclsid, IntPtr pvReserved, [MarshalAs(UnmanagedType.IUnknown)] out object ppunk);

        public ISldWorks Connect()
        {
            // Return cached instance if still alive
            if (_swApp != null)
            {
                try
                {
                    _ = _swApp.RevisionNumber();
                    return _swApp;
                }
                catch
                {
                    _swApp = null;
                }
            }

            // Try to attach to running SolidWorks
            try
            {
                Type swType = Type.GetTypeFromProgID("SldWorks.Application");
                if (swType != null)
                {
                    _swApp = (ISldWorks)Activator.CreateInstance(swType);
                    _swApp.Visible = true;
                    Console.WriteLine($"[OK] Connected to SolidWorks {_swApp.RevisionNumber()}");
                    return _swApp;
                }
            }
            catch (Exception ex)
            {
                Console.WriteLine($"[ERROR] Failed to connect: {ex.Message}");
            }

            throw new Exception("Cannot connect to SolidWorks. Make sure SolidWorks is installed properly.");
        }

        public void Disconnect()
        {
            if (_swApp != null)
            {
                Marshal.ReleaseComObject(_swApp);
                _swApp = null;
                Console.WriteLine("[OK] Released SolidWorks connection");
            }
        }
    }
}
