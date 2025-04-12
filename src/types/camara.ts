export interface CameraInfo {
    marker: L.Marker | null;
    position: { lat: number; lng: number };
    index: number;
    name: string;
    isAlerting?: boolean;    // 新增报警状态
    alertTime?: string;      // 新增报警时间
  }
  
  export interface Activity {
    content: string;
    timestamp: string;
  }